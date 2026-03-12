from __future__ import annotations

import hashlib
import io
import time
from dataclasses import dataclass

from django.core.files.base import ContentFile
from django.db import transaction
from PIL import Image, ImageChops, ImageFilter

from .models import WatermarkRemovalTask


@dataclass(frozen=True)
class RemovalResult:
    output_bytes: bytes
    output_format: str
    width: int
    height: int
    sha256: str
    processing_ms: int
    peak_memory_kb: int


class WatermarkRemovalService:
    @staticmethod
    def _estimate_threshold(gray_diff: Image.Image) -> int:
        hist = gray_diff.histogram()
        total = sum(hist)
        if total <= 0:
            return 16
        target = int(total * 0.95)
        acc = 0
        for i, count in enumerate(hist):
            acc += count
            if acc >= target:
                return max(12, i)
        return 16

    @staticmethod
    def _corner_mask(size: tuple[int, int], ratio: float = 0.25) -> Image.Image:
        w, h = size
        cw = int(w * ratio)
        ch = int(h * ratio)
        m = Image.new("L", (w, h), 0)
        draw = Image.new("L", (cw, ch), 255)
        m.paste(draw, (0, 0))
        m.paste(draw, (w - cw, 0))
        m.paste(draw, (0, h - ch))
        m.paste(draw, (w - cw, h - ch))
        return m

    @staticmethod
    def _build_watermark_mask(img_rgb: Image.Image, algorithm: str) -> Image.Image:
        blurred = img_rgb.filter(ImageFilter.MedianFilter(size=9))
        diff = ImageChops.difference(img_rgb, blurred)
        diff_gray = diff.convert("L")
        t = WatermarkRemovalService._estimate_threshold(diff_gray)
        mask = diff_gray.point(lambda p: 255 if p >= t else 0)
        mask = mask.filter(ImageFilter.MaxFilter(size=5))
        mask = mask.filter(ImageFilter.GaussianBlur(radius=1))

        if algorithm == WatermarkRemovalTask.Algorithm.CORNER_LOGO:
            mask = ImageChops.multiply(mask, WatermarkRemovalService._corner_mask(img_rgb.size, ratio=0.28))
        return mask

    @staticmethod
    def _pil_inpaint(img_rgb: Image.Image, mask_l: Image.Image) -> Image.Image:
        if mask_l.getbbox() is None:
            return img_rgb

        soft_mask = mask_l.convert("L").filter(ImageFilter.GaussianBlur(radius=2))

        blurred = img_rgb.filter(ImageFilter.MedianFilter(size=9)).filter(ImageFilter.GaussianBlur(radius=1))
        return Image.composite(blurred, img_rgb, soft_mask)

    @staticmethod
    def remove_watermark(
        *,
        input_file,
        algorithm: str,
        progress_cb=None,
    ) -> RemovalResult:
        start = time.perf_counter()
        peak_kb = 0

        try:
            import tracemalloc

            tracemalloc.start()
            track_memory = True
        except Exception:
            track_memory = False

        if progress_cb:
            progress_cb(5)

        input_file.seek(0)
        with Image.open(input_file) as img:
            img.load()
            width, height = img.size
            img_rgb = img.convert("RGB")

        if progress_cb:
            progress_cb(25)

        mask = WatermarkRemovalService._build_watermark_mask(img_rgb, algorithm)

        if progress_cb:
            progress_cb(45)

        out_img = WatermarkRemovalService._pil_inpaint(img_rgb, mask)

        if progress_cb:
            progress_cb(90)

        buf = io.BytesIO()
        out_img.save(buf, format="PNG", optimize=True)
        output_bytes = buf.getvalue()
        sha256 = hashlib.sha256(output_bytes).hexdigest()

        if track_memory:
            current, peak = tracemalloc.get_traced_memory()
            peak_kb = int(peak / 1024)
            tracemalloc.stop()

        processing_ms = int((time.perf_counter() - start) * 1000)
        return RemovalResult(
            output_bytes=output_bytes,
            output_format="PNG",
            width=width,
            height=height,
            sha256=sha256,
            processing_ms=processing_ms,
            peak_memory_kb=peak_kb,
        )

    @staticmethod
    @transaction.atomic
    def process_task(task_id, progress_cb=None) -> WatermarkRemovalTask:
        task = WatermarkRemovalTask.objects.select_for_update().get(id=task_id)
        task.mark_processing()

        def _set_progress(p: int):
            p = max(0, min(100, int(p)))
            WatermarkRemovalTask.objects.filter(id=task_id).update(progress=p)
            if progress_cb:
                progress_cb(p)

        try:
            input_file = task.input_image.open("rb")
            try:
                result = WatermarkRemovalService.remove_watermark(
                    input_file=input_file,
                    algorithm=task.algorithm,
                    progress_cb=_set_progress,
                )
            finally:
                input_file.close()

            output_name = f"unwatermark/outputs/{task.id}.png"
            task.output_image.save(output_name, ContentFile(result.output_bytes), save=False)
            task.output_format = result.output_format
            task.output_size_bytes = len(result.output_bytes)
            task.input_width = result.width
            task.input_height = result.height
            task.processing_ms = result.processing_ms
            task.peak_memory_kb = result.peak_memory_kb
            task.progress = 100
            task.error_code = ""
            task.error_message = ""
            task.save(
                update_fields=[
                    "output_image",
                    "output_format",
                    "output_size_bytes",
                    "input_width",
                    "input_height",
                    "processing_ms",
                    "peak_memory_kb",
                    "progress",
                    "error_code",
                    "error_message",
                    "updated_time",
                ]
            )
            task.mark_completed()
            return task
        except Exception as e:
            task.mark_failed("PROCESS_FAILED", str(e))
            raise

from __future__ import annotations

from typing import Any

from constance import config as constance_config
from django.utils.translation import gettext_lazy as _
from PIL import Image, UnidentifiedImageError
from PIL.Image import DecompressionBombError
from rest_framework import serializers

from .models import WatermarkRemovalTask

SUPPORTED_IMAGE_FORMATS = {"JPEG", "JPG", "PNG", "WEBP"}
DEFAULT_MAX_UPLOAD_BYTES = 10 * 1024 * 1024


class WatermarkRemovalTaskSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()
    status_url = serializers.SerializerMethodField()

    class Meta:
        model = WatermarkRemovalTask
        fields = [
            "id",
            "original_filename",
            "mode",
            "algorithm",
            "status",
            "progress",
            "created_time",
            "updated_time",
            "started_time",
            "finished_time",
            "input_size_bytes",
            "input_width",
            "input_height",
            "input_format",
            "output_size_bytes",
            "output_format",
            "processing_ms",
            "peak_memory_kb",
            "error_code",
            "error_message",
            "download_url",
            "status_url",
        ]
        read_only_fields = fields

    def get_download_url(self, obj: WatermarkRemovalTask) -> str | None:
        if obj.status != WatermarkRemovalTask.Status.COMPLETED or not obj.output_image:
            return None
        request = self.context.get("request")
        if not request:
            return None
        return request.build_absolute_uri(f"/api/v1/unwatermark/tasks/{obj.id}/download/")

    def get_status_url(self, obj: WatermarkRemovalTask) -> str | None:
        request = self.context.get("request")
        if not request:
            return None
        return request.build_absolute_uri(f"/api/v1/unwatermark/tasks/{obj.id}/status/")


class WatermarkRemovalTaskCreateSerializer(serializers.ModelSerializer):
    input_image = serializers.ImageField(required=True)
    mode = serializers.ChoiceField(choices=WatermarkRemovalTask.Mode.choices, required=False)
    algorithm = serializers.ChoiceField(choices=WatermarkRemovalTask.Algorithm.choices, required=False)

    class Meta:
        model = WatermarkRemovalTask
        fields = ["input_image", "mode", "algorithm"]

    def validate(self, attrs: dict[str, Any]):
        request = self.context.get("request")
        if not request:
            return attrs
        if "mode" not in attrs:
            mode = request.query_params.get("mode")
            if mode:
                attrs["mode"] = mode
        if "algorithm" not in attrs:
            algorithm = request.query_params.get("algorithm")
            if algorithm:
                attrs["algorithm"] = algorithm
        return attrs

    def validate_input_image(self, value):
        max_bytes = int(getattr(constance_config, "MAX_UPLOAD_SIZE", DEFAULT_MAX_UPLOAD_BYTES) or DEFAULT_MAX_UPLOAD_BYTES)
        if value.size > max_bytes:
            raise serializers.ValidationError(_("文件大小不能超过 %(mb)sMB") % {"mb": max(1, max_bytes // (1024 * 1024))})

        try:
            value.seek(0)
            img = Image.open(value)
            img.verify()
            fmt = (img.format or "").upper()
        except (UnidentifiedImageError, DecompressionBombError):
            raise serializers.ValidationError(_("图片格式不正确或图片存在安全风险"))
        except Exception:
            raise serializers.ValidationError(_("图片解析失败"))
        finally:
            try:
                value.seek(0)
            except Exception:
                pass

        if fmt == "JPG":
            fmt = "JPEG"
        if fmt not in SUPPORTED_IMAGE_FORMATS:
            raise serializers.ValidationError(_("仅支持 JPG/PNG/WebP 格式"))
        return value

    def create(self, validated_data: dict[str, Any]) -> WatermarkRemovalTask:
        upload = validated_data["input_image"]
        mode = validated_data.get("mode", WatermarkRemovalTask.Mode.ASYNC)
        algorithm = validated_data.get("algorithm", WatermarkRemovalTask.Algorithm.AUTO)

        original_filename = upload.name
        request = self.context.get("request")
        user = getattr(request, "user", None) if request else None
        create_kwargs: dict[str, Any] = {
            "original_filename": original_filename,
            "input_image": upload,
            "input_size_bytes": upload.size,
            "mode": mode,
            "algorithm": algorithm,
        }
        if user and getattr(user, "is_authenticated", False):
            create_kwargs["created_by"] = user
            create_kwargs["updated_by"] = user
        task = WatermarkRemovalTask.objects.create(
            **create_kwargs,
        )
        return task


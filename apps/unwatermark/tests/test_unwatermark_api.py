import io
from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient

from apps.unwatermark.models import WatermarkRemovalTask

User = get_user_model()


def _make_png_bytes(size=(64, 64), color=(120, 80, 200)):
    img = Image.new("RGB", size, color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.mark.django_db
class TestUnwatermarkAPI:
    def setup_method(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="u1", password="pass123456")
        self.other = User.objects.create_user(username="u2", password="pass123456")
        self.base_url = "/api/v1/unwatermark/tasks/"

    def test_create_task_requires_auth(self):
        img_bytes = _make_png_bytes()
        upload = SimpleUploadedFile("a.png", img_bytes, content_type="image/png")
        resp = self.client.post(self.base_url, {"input_image": upload}, format="multipart")
        assert resp.status_code in (401, 403)

    def test_create_task_async(self):
        self.client.force_authenticate(user=self.user)
        img_bytes = _make_png_bytes()
        upload = SimpleUploadedFile("a.png", img_bytes, content_type="image/png")

        with patch("apps.unwatermark.views.remove_watermark_task.delay") as mock_delay:
            mock_delay.return_value.id = "celery-1"
            resp = self.client.post(
                self.base_url,
                {"input_image": upload, "mode": "async", "algorithm": "auto"},
                format="multipart",
            )

        assert resp.status_code == 202
        body = resp.json()
        assert body["code"] == 202
        task_id = body["data"]["id"]
        task = WatermarkRemovalTask.objects.get(id=task_id)
        assert task.created_by_id == self.user.id
        assert task.status == WatermarkRemovalTask.Status.PENDING

    def test_create_task_sync_and_download(self):
        self.client.force_authenticate(user=self.user)
        img_bytes = _make_png_bytes()
        upload = SimpleUploadedFile("a.png", img_bytes, content_type="image/png")

        def _fake_process_task(task_id, progress_cb=None):
            task = WatermarkRemovalTask.objects.get(id=task_id)
            task.status = WatermarkRemovalTask.Status.COMPLETED
            task.progress = 100
            task.output_image.save(f"unwatermark/outputs/{task.id}.png", SimpleUploadedFile("o.png", img_bytes))
            task.save()
            return task

        with patch("apps.unwatermark.views.WatermarkRemovalService.process_task", side_effect=_fake_process_task):
            resp = self.client.post(
                self.base_url,
                {"input_image": upload, "mode": "sync", "algorithm": "auto"},
                format="multipart",
            )

        assert resp.status_code == 201
        task_id = resp.json()["data"]["id"]

        download = self.client.get(f"{self.base_url}{task_id}/download/")
        assert download.status_code == 200
        assert download["Content-Type"] in ("image/png", "application/octet-stream")

        task = WatermarkRemovalTask.objects.get(id=task_id)
        if task.input_image and hasattr(task.input_image, "path"):
            try:
                task.input_image.delete(save=False)
            except Exception:
                pass
        if task.output_image and hasattr(task.output_image, "path"):
            try:
                task.output_image.delete(save=False)
            except Exception:
                pass

    def test_download_not_completed(self):
        self.client.force_authenticate(user=self.user)
        task = WatermarkRemovalTask.objects.create(
            original_filename="a.png",
            input_image=SimpleUploadedFile("a.png", _make_png_bytes(), content_type="image/png"),
            input_size_bytes=100,
            mode=WatermarkRemovalTask.Mode.ASYNC,
            algorithm=WatermarkRemovalTask.Algorithm.AUTO,
            created_by=self.user,
            updated_by=self.user,
        )
        download = self.client.get(f"{self.base_url}{task.id}/download/")
        assert download.status_code == 409

    def test_list_is_paginated(self):
        self.client.force_authenticate(user=self.user)
        for i in range(25):
            WatermarkRemovalTask.objects.create(
                original_filename=f"a{i}.png",
                input_image=SimpleUploadedFile(f"a{i}.png", _make_png_bytes(), content_type="image/png"),
                input_size_bytes=100,
                mode=WatermarkRemovalTask.Mode.ASYNC,
                algorithm=WatermarkRemovalTask.Algorithm.AUTO,
                created_by=self.user,
                updated_by=self.user,
            )

        resp = self.client.get(self.base_url)
        assert resp.status_code == 200
        body = resp.json()
        assert "results" in body["data"]
        assert body["data"]["count"] >= 25

    def test_other_user_cannot_access(self):
        task = WatermarkRemovalTask.objects.create(
            original_filename="a.png",
            input_image=SimpleUploadedFile("a.png", _make_png_bytes(), content_type="image/png"),
            input_size_bytes=100,
            mode=WatermarkRemovalTask.Mode.ASYNC,
            algorithm=WatermarkRemovalTask.Algorithm.AUTO,
        )
        task.created_by_id = self.user.id
        task.updated_by_id = self.user.id
        task.save(update_fields=["created_by", "updated_by"])

        self.client.force_authenticate(user=self.other)
        resp = self.client.get(f"{self.base_url}{task.id}/")
        assert resp.status_code == 404

    def test_reject_oversize(self):
        self.client.force_authenticate(user=self.user)
        big = b"0" * (10 * 1024 * 1024 + 1)
        upload = SimpleUploadedFile("big.png", big, content_type="image/png")
        resp = self.client.post(self.base_url, {"input_image": upload}, format="multipart")
        assert resp.status_code == 400

    def test_reject_invalid_format(self):
        self.client.force_authenticate(user=self.user)
        upload = SimpleUploadedFile("a.txt", b"not image", content_type="text/plain")
        resp = self.client.post(self.base_url, {"input_image": upload}, format="multipart")
        assert resp.status_code == 400

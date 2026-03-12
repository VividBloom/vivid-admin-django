import os
import uuid

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.common.models import BaseAuditModel


def _upload_input_path(instance, filename):
    ext = filename.split(".")[-1].lower() if "." in filename else "bin"
    filename = f"{instance.id}.{ext}"
    return os.path.join("unwatermark", "inputs", filename)


def _upload_output_path(instance, filename):
    ext = filename.split(".")[-1].lower() if "." in filename else "png"
    filename = f"{instance.id}.{ext}"
    return os.path.join("unwatermark", "outputs", filename)


class WatermarkRemovalTask(BaseAuditModel):
    class Status(models.TextChoices):
        PENDING = "pending", _("等待中")
        PROCESSING = "processing", _("处理中")
        COMPLETED = "completed", _("已完成")
        FAILED = "failed", _("失败")
        CANCELED = "canceled", _("已取消")

    class Mode(models.TextChoices):
        SYNC = "sync", _("同步")
        ASYNC = "async", _("异步")

    class Algorithm(models.TextChoices):
        AUTO = "auto", _("自动")
        CORNER_LOGO = "corner_logo", _("角落 Logo")
        TEXT = "text", _("文字水印")
        FULL_SCENE = "full_scene", _("全图")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    original_filename = models.CharField(_("原始文件名"), max_length=255)
    input_image = models.ImageField(_("输入图片"), upload_to=_upload_input_path)
    input_size_bytes = models.PositiveIntegerField(_("输入大小(字节)"), default=0)
    input_width = models.PositiveIntegerField(_("输入宽度"), default=0)
    input_height = models.PositiveIntegerField(_("输入高度"), default=0)
    input_format = models.CharField(_("输入格式"), max_length=20, blank=True)

    mode = models.CharField(_("处理模式"), max_length=10, choices=Mode.choices, default=Mode.ASYNC)
    algorithm = models.CharField(_("算法"), max_length=20, choices=Algorithm.choices, default=Algorithm.AUTO)

    status = models.CharField(_("状态"), max_length=20, choices=Status.choices, default=Status.PENDING)
    progress = models.PositiveSmallIntegerField(_("进度(0-100)"), default=0)

    celery_task_id = models.CharField(_("Celery 任务ID"), max_length=255, blank=True)
    started_time = models.DateTimeField(_("开始时间"), null=True, blank=True)
    finished_time = models.DateTimeField(_("完成时间"), null=True, blank=True)

    output_image = models.ImageField(_("输出图片"), upload_to=_upload_output_path, blank=True)
    output_format = models.CharField(_("输出格式"), max_length=20, blank=True)
    output_size_bytes = models.PositiveIntegerField(_("输出大小(字节)"), default=0)

    processing_ms = models.PositiveIntegerField(_("处理耗时(ms)"), default=0)
    peak_memory_kb = models.PositiveIntegerField(_("峰值内存(KB)"), default=0)

    error_code = models.CharField(_("错误码"), max_length=50, blank=True)
    error_message = models.TextField(_("错误信息"), blank=True)

    class Meta:
        verbose_name = _("去水印任务")
        verbose_name_plural = verbose_name
        ordering = ["-created_time"]
        indexes = [
            models.Index(fields=["-created_time"]),
            models.Index(fields=["status", "-created_time"]),
            models.Index(fields=["created_by", "-created_time"]),
        ]

    def mark_processing(self):
        self.status = self.Status.PROCESSING
        self.started_time = timezone.now()
        self.progress = max(self.progress, 1)
        self.save(update_fields=["status", "started_time", "progress", "updated_time"])

    def mark_completed(self):
        self.status = self.Status.COMPLETED
        self.finished_time = timezone.now()
        self.progress = 100
        self.save(update_fields=["status", "finished_time", "progress", "updated_time"])

    def mark_failed(self, error_code: str, error_message: str):
        self.status = self.Status.FAILED
        self.finished_time = timezone.now()
        self.error_code = error_code
        self.error_message = error_message
        self.save(
            update_fields=[
                "status",
                "finished_time",
                "error_code",
                "error_message",
                "updated_time",
            ]
        )

    def mark_canceled(self):
        self.status = self.Status.CANCELED
        self.finished_time = timezone.now()
        self.save(update_fields=["status", "finished_time", "updated_time"])


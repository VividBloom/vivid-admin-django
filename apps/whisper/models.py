import os
import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models import BaseAuditModel


def video_upload_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f'{uuid.uuid4()}.{ext}'
    return os.path.join('whisper/videos', filename)

class TranscriptionTask(BaseAuditModel):
    """
    语音转写任务模型
    """
    class Status(models.TextChoices):
        PENDING = 'pending', _('等待中')
        PROCESSING = 'processing', _('处理中')
        COMPLETED = 'completed', _('已完成')
        FAILED = 'failed', _('失败')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    video_file = models.FileField(_('视频文件'), upload_to=video_upload_path)
    original_filename = models.CharField(_('原始文件名'), max_length=255)
    status = models.CharField(_('状态'), max_length=20, choices=Status.choices, default=Status.PENDING)
    language = models.CharField(_('语言'), max_length=10, default='auto', help_text=_('目标语言代码，如 en, zh'))
    duration = models.FloatField(_('时长(秒)'), null=True, blank=True)
    error_message = models.TextField(_('错误信息'), blank=True)
    
    # 结果字段
    detected_language = models.CharField(_('检测到的语言'), max_length=50, blank=True)
    result_json = models.JSONField(_('转写结果JSON'), null=True, blank=True)
    
    # 字幕文件路径 (相对路径)
    subtitle_cn = models.CharField(_('中文字幕'), max_length=255, blank=True)
    subtitle_en = models.CharField(_('英文字幕'), max_length=255, blank=True)
    subtitle_bilingual = models.CharField(_('双语字幕'), max_length=255, blank=True)

    class Meta:
        verbose_name = _('转写任务')
        verbose_name_plural = verbose_name
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.original_filename} ({self.get_status_display()})"

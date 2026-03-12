from django.db import models

from apps.common.models import BaseAuditModel


class DownloadTask(BaseAuditModel):
    """
    Model to track download tasks.
    """
    STATUS_CHOICES = (
        ('pending', '等待中'),
        ('processing', '处理中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    )

    bvid = models.CharField('BV号', max_length=20, db_index=True)
    title = models.CharField('视频标题', max_length=255, blank=True)
    url = models.URLField('视频地址', max_length=500)
    file_path = models.CharField('文件路径', max_length=500, blank=True, null=True)
    file_size = models.BigIntegerField('文件大小(字节)', default=0)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    progress = models.IntegerField('进度(%)', default=0)
    error_message = models.TextField('错误信息', blank=True, null=True)
    
    class Meta:
        verbose_name = '下载任务'
        verbose_name_plural = '下载任务'
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.bvid} - {self.title or 'Unknown'}"

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.context import get_current_user


class BaseAuditModel(models.Model):
    """
    审计基类模型
    包含 created_time, updated_time, created_by, updated_by 四个通用字段
    """
    created_time = models.DateTimeField(
        default=timezone.now,
        editable=False,
        verbose_name='创建时间'
    )
    updated_time = models.DateTimeField(
        auto_now=True,
        editable=False,
        verbose_name='修改时间'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='%(class)s_created_by',
        verbose_name='创建人',
        default=1,
        editable=False
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='%(class)s_updated_by',
        verbose_name='修改人',
        default=1,
        editable=False
    )

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        user = get_current_user()
        if user and user.is_authenticated:
            if not self.pk:
                self.created_by = user
            self.updated_by = user
        super().save(*args, **kwargs)

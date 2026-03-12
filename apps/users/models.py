
from django.contrib.auth.models import AbstractUser, Group
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models import BaseAuditModel


class User(AbstractUser, BaseAuditModel):
    """自定义用户模型"""
    phone = models.CharField(_('手机号'), max_length=11, blank=True, null=True, unique=True)
    avatar = models.ImageField(_('头像'), upload_to='avatars/', blank=True, null=True)
    
    # Required for unique constraint if email/phone is used as login
    # USERNAME_FIELD = 'username' (default)

    class Meta:
        verbose_name = _('用户')
        verbose_name_plural = verbose_name
        ordering = ['-date_joined']

    def __str__(self):
        return self.username

class Role(Group):
    """角色模型（代理Group）"""
    class Meta:
        proxy = True
        verbose_name = _('角色')
        verbose_name_plural = verbose_name

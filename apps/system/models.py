
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models import BaseAuditModel


class Config(BaseAuditModel):
    """系统配置"""
    key = models.CharField(_('键名'), max_length=50, unique=True)
    value = models.TextField(_('键值'), blank=True)
    description = models.CharField(_('描述'), max_length=200, blank=True)
    is_public = models.BooleanField(_('是否公开'), default=False)
    # created_at/updated_at removed, inherited from BaseAuditModel

    class Meta:
        verbose_name = _('系统配置')
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.key

class Dict(BaseAuditModel):
    """数据字典"""
    code = models.CharField(_('编码'), max_length=50, unique=True)
    name = models.CharField(_('名称'), max_length=50)
    description = models.CharField(_('描述'), max_length=200, blank=True)
    # created_at/updated_at removed, inherited from BaseAuditModel

    class Meta:
        verbose_name = _('数据字典')
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name

class DictItem(BaseAuditModel):
    """字典项"""
    dict = models.ForeignKey(Dict, on_delete=models.CASCADE, related_name='items', verbose_name=_('字典'))
    label = models.CharField(_('标签'), max_length=50)
    value = models.CharField(_('值'), max_length=50)
    sort = models.IntegerField(_('排序'), default=0)
    is_active = models.BooleanField(_('启用'), default=True)
    # created_at/updated_at removed, inherited from BaseAuditModel

    class Meta:
        verbose_name = _('字典项')
        verbose_name_plural = verbose_name
        ordering = ['sort', 'id']
        unique_together = ('dict', 'value')

    def __str__(self):
        return f"{self.dict.code} - {self.label}"

class OperationLog(BaseAuditModel):
    """操作日志"""
    module = models.CharField(_('模块'), max_length=50, blank=True)
    action = models.CharField(_('动作'), max_length=50, blank=True)
    method = models.CharField(_('请求方法'), max_length=10)
    path = models.CharField(_('请求路径'), max_length=200)
    params = models.JSONField(_('请求参数'), blank=True, null=True)
    ip = models.GenericIPAddressField(_('IP地址'), blank=True, null=True)
    user_agent = models.TextField(_('User-Agent'), blank=True)
    status_code = models.IntegerField(_('状态码'), default=200)
    response_time = models.FloatField(_('响应时间(ms)'), default=0)

    class Meta:
        verbose_name = _('操作日志')
        verbose_name_plural = verbose_name
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.created_by} - {self.action} - {self.created_time}"

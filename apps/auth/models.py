from django.contrib.auth.models import Group, Permission
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models import BaseAuditModel


class RoleProfile(BaseAuditModel):
    """角色扩展信息（实现角色继承）"""
    group = models.OneToOneField(Group, on_delete=models.CASCADE, related_name='profile', verbose_name=_('关联角色'))
    parent = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True, related_name='children_profiles', verbose_name=_('父级角色'))
    description = models.CharField(_('描述'), max_length=200, blank=True)
    # created_at/updated_at inherited

    class Meta:
        verbose_name = _('角色扩展')
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.group.name} Profile"

class Menu(BaseAuditModel):
    """菜单管理"""
    name = models.CharField(_('菜单名称'), max_length=50)
    path = models.CharField(_('路由路径'), max_length=200, blank=True, null=True)
    component = models.CharField(_('前端组件'), max_length=200, blank=True, null=True)
    permission = models.ForeignKey(Permission, on_delete=models.SET_NULL, null=True, blank=True, related_name='menus', verbose_name=_('关联权限'))
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children', verbose_name=_('父级菜单'))
    sort = models.IntegerField(_('排序'), default=0)
    icon = models.CharField(_('图标'), max_length=50, blank=True, null=True)
    is_visible = models.BooleanField(_('是否可见'), default=True)
    # created_at/updated_at inherited

    class Meta:
        verbose_name = _('菜单')
        verbose_name_plural = verbose_name
        ordering = ['sort', 'id']

    def __str__(self):
        return self.name

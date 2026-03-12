
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _

from apps.common.admin import BaseAuditAdmin

from .models import Menu, RoleProfile


class RoleProfileInline(admin.StackedInline):
    model = RoleProfile
    can_delete = False
    verbose_name_plural = _('角色扩展信息')
    readonly_fields = ('created_time', 'updated_time', 'created_by', 'updated_by')

class RoleAdmin(BaseGroupAdmin):
    inlines = (RoleProfileInline,)
    list_display = ('name', 'get_description', 'get_parent')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('profile', 'profile__parent')
    
    def get_description(self, obj):
        return obj.profile.description if hasattr(obj, 'profile') else ''
    get_description.short_description = _('描述')
    
    def get_parent(self, obj):
        return obj.profile.parent.name if hasattr(obj, 'profile') and obj.profile.parent else '-'
    get_parent.short_description = _('父级角色')

# Re-register Group with RoleAdmin
admin.site.unregister(Group)
admin.site.register(Group, RoleAdmin)

@admin.register(Menu)
class MenuAdmin(BaseAuditAdmin):
    list_display = ('name', 'path', 'component', 'permission', 'parent', 'sort', 'is_visible')
    list_select_related = ('parent', 'permission', 'created_by', 'updated_by')
    list_filter = ('is_visible', 'parent')
    search_fields = ('name', 'path', 'component', 'permission__codename')
    ordering = ('sort', 'id')
    raw_id_fields = ('permission', 'parent')

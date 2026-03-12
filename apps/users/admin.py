from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _

from apps.auth.models import RoleProfile

from .models import Role, User

# Try to unregister Group to avoid AlreadyRegistered errors if auth app does it too
try:
    admin.site.unregister(Group)
except admin.sites.NotRegistered:
    pass

class RoleProfileInline(admin.StackedInline):
    model = RoleProfile
    fk_name = 'group'
    can_delete = False
    verbose_name_plural = _('角色扩展信息')
    readonly_fields = ('created_time', 'updated_time', 'created_by', 'updated_by')

@admin.register(Role)
class RoleAdmin(GroupAdmin):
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

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    自定义用户Admin，集成审计字段显示
    """
    readonly_fields = UserAdmin.readonly_fields + ('created_time', 'updated_time', 'created_by', 'updated_by')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Audit Info', {
            'fields': ('created_time', 'updated_time', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )
    
    list_display = UserAdmin.list_display + ('created_time', 'updated_time')
    search_fields = UserAdmin.search_fields + ('created_by__username', 'updated_by__username')

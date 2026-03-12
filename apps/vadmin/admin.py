from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import AdminLog, SystemSetting
from .options import VModelAdmin


class SystemSettingAdmin(VModelAdmin):
    list_display = ("key", "value", "description", "is_public")
    list_filter = ("is_public",)
    search_fields = ("key", "description")
    list_editable = ("value", "is_public")

class AdminLogAdmin(VModelAdmin):
    list_display = ("action_time", "user", "content_type", "object_repr", "action_flag", "change_message")
    list_filter = ("action_time", "user", "content_type", "action_flag")
    search_fields = ("object_repr", "change_message")
    date_hierarchy = "action_time"
    readonly_fields = ("action_time", "user", "content_type", "object_id", "object_repr", "action_flag", "change_message")

    def has_add_permission(self, request):
        return False
        
    def has_change_permission(self, request, obj=None):
        return False
        
    def has_delete_permission(self, request, obj=None):
        return False

admin.site.register(SystemSetting, SystemSettingAdmin)
admin.site.register(AdminLog, AdminLogAdmin)

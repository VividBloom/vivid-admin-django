from django.contrib import admin

from apps.common.admin import BaseAuditAdmin

from .models import Config, Dict, DictItem, OperationLog


@admin.register(Config)
class ConfigAdmin(BaseAuditAdmin):
    list_display = ('key', 'value', 'description', 'updated_time')
    list_select_related = ('created_by', 'updated_by')
    search_fields = ('key', 'description')

@admin.register(Dict)
class DictAdmin(BaseAuditAdmin):
    list_display = ('code', 'name', 'updated_time')
    list_select_related = ('created_by', 'updated_by')
    search_fields = ('code', 'name')

@admin.register(DictItem)
class DictItemAdmin(BaseAuditAdmin):
    list_display = ('dict', 'label', 'value', 'sort', 'updated_time')
    list_select_related = ('dict', 'created_by', 'updated_by')
    search_fields = ('label', 'value')
    list_filter = ('dict',)

@admin.register(OperationLog)
class OperationLogAdmin(admin.ModelAdmin):
    list_display = ('created_by', 'module', 'action', 'status_code', 'created_time')
    list_select_related = ('created_by',)
    list_filter = ('module', 'action', 'status_code')
    search_fields = ('created_by__username', 'path', 'params')
    readonly_fields = ('created_by', 'module', 'action', 'method', 'path', 'params', 'ip', 'user_agent', 'status_code', 'response_time', 'created_time', 'updated_time', 'updated_by')

    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

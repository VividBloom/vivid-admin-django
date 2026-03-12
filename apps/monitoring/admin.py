from django.contrib import admin
from django_celery_results.admin import TaskResultAdmin
from django_celery_results.models import TaskResult

from .models import SQLLog


@admin.register(SQLLog)
class SQLLogAdmin(admin.ModelAdmin):
    list_display = ('method', 'path', 'duration', 'is_slow', 'timestamp')
    list_filter = ('is_slow', 'method', 'timestamp')
    search_fields = ('path', 'sql')
    readonly_fields = ('sql', 'duration', 'path', 'method', 'is_slow', 'timestamp')
    
    def has_add_permission(self, request):
        return False
        
    def has_change_permission(self, request, obj=None):
        return False

# TaskResult is already registered by django_celery_results
# We can customize it here if needed, e.g., unregister and re-register with custom class
# admin.site.unregister(TaskResult)
# @admin.register(TaskResult)
# class CustomTaskResultAdmin(TaskResultAdmin):
#     pass

from django.contrib import admin

from .models import DownloadTask


@admin.register(DownloadTask)
class DownloadTaskAdmin(admin.ModelAdmin):
    list_display = ('bvid', 'title', 'status', 'progress', 'file_size', 'created_time')
    list_filter = ('status', 'created_time')
    search_fields = ('bvid', 'title', 'url')
    readonly_fields = ('progress', 'error_message', 'file_path', 'file_size')

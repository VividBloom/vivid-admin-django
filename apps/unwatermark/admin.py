from django.contrib import admin

from .models import WatermarkRemovalTask


@admin.register(WatermarkRemovalTask)
class WatermarkRemovalTaskAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "original_filename",
        "status",
        "mode",
        "algorithm",
        "progress",
        "created_time",
        "updated_time",
    )
    list_filter = ("status", "mode", "algorithm", "created_time")
    search_fields = ("id", "original_filename", "error_code", "error_message")
    ordering = ("-created_time",)


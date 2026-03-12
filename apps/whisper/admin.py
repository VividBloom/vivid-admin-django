from django.contrib import admin

from .models import TranscriptionTask


@admin.register(TranscriptionTask)
class TranscriptionTaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'original_filename', 'status', 'language', 'duration', 'created_time', 'updated_time')
    list_filter = ('status', 'language', 'created_time')
    search_fields = ('original_filename', 'id')
    readonly_fields = ('created_time', 'updated_time', 'result_json', 'error_message')
    list_select_related = ('created_by', 'updated_by')

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)

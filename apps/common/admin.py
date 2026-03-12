from django.contrib import admin


class BaseAuditAdmin(admin.ModelAdmin):
    """
    审计字段只读Admin基类
    """
    readonly_fields = ('created_time', 'updated_time', 'created_by', 'updated_by')

    def save_model(self, request, obj, form, change):
        # Admin saving logic usually handles by model save method, 
        # but if we want to ensure request.user is used even if middleware fails?
        # Middleware sets thread local user, model save uses it.
        # So we don't need to override save_model unless middleware is not used.
        # But we added middleware.
        super().save_model(request, obj, form, change)

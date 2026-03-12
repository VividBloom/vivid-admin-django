from django.utils.deprecation import MiddlewareMixin

from .models import SystemSetting


class SystemSettingsMiddleware(MiddlewareMixin):
    """
    Middleware to inject public system settings into the request object.
    This allows easy access to settings like 'site_title', 'maintenance_mode', etc.
    throughout the application (views, templates).
    """
    def process_request(self, request):
        # Fetch all public settings
        try:
            settings_qs = SystemSetting.objects.filter(is_public=True)
            settings_dict = {s.key: s.value for s in settings_qs}
            
            # Attach to request
            request.system_settings = settings_dict
            
        except Exception:
            # Fallback if DB is not ready or other error
            request.system_settings = {}

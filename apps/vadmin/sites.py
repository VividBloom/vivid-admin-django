from django.contrib.admin import AdminSite
from django.template.response import TemplateResponse
from django.urls import path
from django.utils.decorators import method_decorator
from django.utils.translation import gettext_lazy as _
from django.views.decorators.cache import never_cache


class VAdminSite(AdminSite):
    site_header = _("Vivid Admin")
    site_title = _("Vivid Admin Portal")
    index_title = _("Dashboard")
    
    # Custom templates
    index_template = "vadmin/index.html"
    login_template = "vadmin/login.html"
    app_index_template = "vadmin/app_index.html"
    
    def get_urls(self):
        urls = super().get_urls()
        # Add custom URLs here if needed
        return urls

    @method_decorator(never_cache)
    def index(self, request, extra_context=None):
        """
        Display the main dashboard.
        """
        app_list = self.get_app_list(request)
        
        context = {
            **self.each_context(request),
            "title": self.index_title,
            "subtitle": None,
            "app_list": app_list,
            **(extra_context or {}),
        }
        
        request.current_app = self.name
        
        return TemplateResponse(request, self.index_template, context)

site = VAdminSite(name="vadmin")

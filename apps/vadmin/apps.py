from django.apps import AppConfig
from django.contrib.admin.apps import AdminConfig


class VAdminConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.vadmin'
    label = 'vadmin'
    verbose_name = 'Vivid Admin'

    def ready(self):
        super().ready()

class MyAdminConfig(AdminConfig):
    default_site = 'apps.vadmin.sites.VAdminSite'

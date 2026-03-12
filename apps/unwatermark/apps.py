from django.apps import AppConfig


class UnwatermarkConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.unwatermark"
    verbose_name = "图片去水印"


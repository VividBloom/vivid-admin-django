from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class WhisperConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.whisper'
    verbose_name = _('语音转写')

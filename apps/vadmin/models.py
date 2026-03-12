from django.contrib.admin.models import LogEntry
from django.db import models
from django.utils.translation import gettext_lazy as _


class SystemSetting(models.Model):
    key = models.CharField(_("Key"), max_length=100, unique=True)
    value = models.TextField(_("Value"))
    description = models.CharField(_("Description"), max_length=255, blank=True)
    is_public = models.BooleanField(_("Is Public"), default=False)
    
    class Meta:
        verbose_name = _("System Setting")
        verbose_name_plural = _("System Settings")
        ordering = ["key"]
        
    def __str__(self):
        return f"{self.key}: {self.value}"

class AdminLog(LogEntry):
    class Meta:
        proxy = True
        verbose_name = _("Admin Log")
        verbose_name_plural = _("Admin Logs")

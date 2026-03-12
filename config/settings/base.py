
"""
Base settings to build other settings files upon.
"""

from config.settings.components.assets import *
from config.settings.components.caches import *
from config.settings.components.celery import *
# Import settings from components
from config.settings.components.common import *
from config.settings.components.constance import *
from config.settings.components.database import *
from config.settings.components.drf import *
from config.settings.components.i18n import *
from config.settings.components.logging import *
from config.settings.components.security import *
from config.settings.env import BASE_DIR, env

INSTALLED_APPS += [
    'django_celery_results',
    'apps.whisper',
    'apps.translation',
    'apps.monitoring',
]

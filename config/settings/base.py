
"""
Base settings to build other settings files upon.
"""

from config.settings.env import env, BASE_DIR

# Import settings from components
from config.settings.components.common import *
from config.settings.components.database import *
from config.settings.components.caches import *
from config.settings.components.security import *
from config.settings.components.i18n import *
from config.settings.components.assets import *
from config.settings.components.logging import *
from config.settings.components.drf import *
from config.settings.components.constance import *
from config.settings.components.celery import *

INSTALLED_APPS += [
    'django_celery_results',
    'apps.whisper',
    'apps.translation',
    'apps.monitoring',
]

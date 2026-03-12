
from .base import *

DEBUG = env.bool('DJANGO_DEBUG', False)

# In production, ALLOWED_HOSTS is required
ALLOWED_HOSTS = env.list('DJANGO_ALLOWED_HOSTS')

# Security
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# Database Router
DATABASE_ROUTERS = ['vivid_admin.db.routers.PrimaryReplicaRouter']

# Use custom database backend for slow query logging if configured
# DATABASES['default']['ENGINE'] = 'apps.common.db.backends.postgresql'


# Logging
LOG_FILE = env('DJANGO_LOG_FILE', default=str(BASE_DIR / 'logs' / 'django.log'))
# Ensure logs directory exists (optional, but helpful)
import os

os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'WARNING',
            'class': 'logging.FileHandler',
            'filename': LOG_FILE,
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'WARNING',
            'propagate': True,
        },
    },
}

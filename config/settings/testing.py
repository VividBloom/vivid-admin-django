
from .base import *

DEBUG = env.bool('DJANGO_DEBUG', False)

# Use a faster password hasher
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Use in-memory email backend
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

# Database for testing
# Use SQLite for faster tests and no dependency on PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Cache to locmem
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}

# Constance Memory Backend for Tests
CONSTANCE_BACKEND = 'constance.backends.memory.MemoryBackend'

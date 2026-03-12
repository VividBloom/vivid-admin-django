
import os

import environ
from django.conf import settings
from django.test import TestCase

from config.settings.env import BASE_DIR


class EnvLoadingTests(TestCase):
    def test_correct_env_loaded(self):
        """Verify that the correct environment variables are loaded based on settings module."""
        # This test is tricky because settings are loaded once at startup.
        # We can inspect the settings object to see if it matches .env.test values.
        
        # In .env.test:
        # DJANGO_SECRET_KEY=django-insecure-key-for-test-environment
        # REDIS_URL=redis://localhost:6379/2
        
        self.assertEqual(settings.SECRET_KEY, 'django-insecure-key-for-test-environment')
        
        # Check Redis URL (accessed via caches or constance)
        # Note: In config/settings/test.py, we might have overridden some settings
        # Let's check what test.py does.
        # It imports base.py which imports components/caches.py which reads REDIS_URL.
        
        # However, test.py usually overrides CACHES to use LocMemCache.
        # Let's check CONSTANCE_REDIS_CONNECTION if it's set
        if hasattr(settings, 'CONSTANCE_REDIS_CONNECTION'):
             self.assertEqual(settings.CONSTANCE_REDIS_CONNECTION, 'redis://localhost:6379/2')

    def test_env_file_existence(self):
        """Verify that all environment files exist."""
        self.assertTrue(os.path.exists(BASE_DIR / '.env.dev'))
        self.assertTrue(os.path.exists(BASE_DIR / '.env.prod'))
        self.assertTrue(os.path.exists(BASE_DIR / '.env.test'))

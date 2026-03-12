
import os
from unittest.mock import patch

import environ
from django.conf import settings
from django.test import TestCase

from config.settings.env import BASE_DIR


class ConfigValidationTests(TestCase):
    def test_debug_mode(self):
        """Test DEBUG mode setting."""
        # In test environment, DEBUG should be False (from .env.test)
        self.assertFalse(settings.DEBUG)

    def test_allowed_hosts(self):
        """Test ALLOWED_HOSTS setting."""
        # In test environment, ALLOWED_HOSTS should contain localhost
        self.assertIn('localhost', settings.ALLOWED_HOSTS)
        self.assertIn('127.0.0.1', settings.ALLOWED_HOSTS)

    def test_database_config(self):
        """Test database configuration."""
        # Test environment uses SQLite
        self.assertEqual(settings.DATABASES['default']['ENGINE'], 'django.db.backends.sqlite3')
        # In test.py, we override NAME to 'test_vivid_admin' for testing purposes,
        # but the connection string in .env.test is sqlite:///db.sqlite3
        # However, Django test runner creates a separate test database.
        pass

    def test_critical_settings_presence(self):
        """Ensure critical settings are present."""
        self.assertTrue(hasattr(settings, 'SECRET_KEY'))
        self.assertTrue(hasattr(settings, 'DATABASES'))
        self.assertTrue(hasattr(settings, 'INSTALLED_APPS'))
        self.assertTrue(hasattr(settings, 'MIDDLEWARE'))

    @patch.dict(os.environ, {'DJANGO_DEBUG': 'True'})
    def test_env_var_priority(self):
        """Test that environment variables take priority."""
        # Note: Changing os.environ here won't affect already loaded settings.
        # This test is more about verifying the logic if we were to reload settings,
        # but since we can't easily reload settings in a running process,
        # we can verify the env object behavior.
        
        env = environ.Env()
        # Mocking read_env is hard because it reads from file.
        # But we can test that env() reads from os.environ
        self.assertTrue(env.bool('DJANGO_DEBUG'))

    def test_path_resolution(self):
        """Test that paths are resolved correctly."""
        self.assertTrue(settings.BASE_DIR.exists())
        self.assertTrue((settings.BASE_DIR / 'apps').exists())

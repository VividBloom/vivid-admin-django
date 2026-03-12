import os

import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

print("INSTALLED_APPS:")
for app in settings.INSTALLED_APPS:
    print(app)

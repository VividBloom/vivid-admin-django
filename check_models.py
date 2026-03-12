
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from django.apps import apps

try:
    config = apps.get_app_config('monitoring')
    print(f"Monitoring App: {config}")
    print(f"Models: {config.models}")
    if not config.models:
        print("No models found!")
except LookupError:
    print("Monitoring app not found!")

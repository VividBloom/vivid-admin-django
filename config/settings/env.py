
import os
from pathlib import Path

import environ

# Build paths inside the project like this: BASE_DIR / 'subdir'.
# config/settings/env.py -> config/settings -> config -> root
BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env()

# Determine which .env file to load
# Priority:
# 1. DJANGO_ENV environment variable (dev, prod, test)
# 2. Inferred from DJANGO_SETTINGS_MODULE
# 3. Default to .env

django_env = os.environ.get('DJANGO_ENV')
env_file = '.env'

if django_env:
    env_file = f'.env.{django_env}'
else:
    settings_module = os.environ.get('DJANGO_SETTINGS_MODULE', '')
    if 'config.settings.development' in settings_module or 'config.settings.dev' in settings_module:
        env_file = '.env.dev'
    elif 'config.settings.production' in settings_module or 'config.settings.prod' in settings_module:
        env_file = '.env.prod'
    elif 'config.settings.testing' in settings_module or 'config.settings.test' in settings_module:
        env_file = '.env.test'

env_path = BASE_DIR / env_file

if os.path.exists(env_path):
    # overwrite=True allows .env file to override system environment variables if needed,
    # but standard practice is system env vars > .env file.
    # django-environ read_env defaults to NOT overwriting existing env vars.
    environ.Env.read_env(env_path)
    print(f"Loaded configuration from {env_file}")
else:
    # Fallback to .env if specific file not found
    default_env_path = BASE_DIR / '.env'
    if os.path.exists(default_env_path):
        environ.Env.read_env(default_env_path)
        print(f"Loaded configuration from .env (fallback)")
    else:
        print(f"Warning: No configuration file found at {env_path} or .env")

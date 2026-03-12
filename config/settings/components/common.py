
from datetime import timedelta

from config.settings.env import BASE_DIR, env

# Application definition

INSTALLED_APPS = [
    'apps.vadmin.apps.VAdminConfig',
    'apps.vadmin.apps.MyAdminConfig',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'django_filters',
    'guardian',
    'drf_spectacular',
    'constance',
    
    # Local apps
    'apps.common',
    'apps.auth',
    'apps.users',
    'apps.system',
    'apps.content',
    'apps.downloader',
    'apps.unwatermark',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.common.middleware.RequestUserMiddleware',
    'apps.auth.middleware.RBACMiddleware',
    'apps.common.middleware.OperationLogMiddleware',
    'apps.vadmin.middleware.SystemSettingsMiddleware',
    'apps.monitoring.middleware.SQLMonitoringMiddleware',
]

SQL_LOG_THRESHOLD = env.float('SQL_LOG_THRESHOLD', 0.5)
SQL_LOG_TO_DB = env.bool('SQL_LOG_TO_DB', default=True)
SQL_LOG_ENABLE = env.bool('SQL_LOG_ENABLE', default=False)

ROOT_URLCONF = 'config.urls'

WSGI_APPLICATION = 'config.wsgi.application'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Password validation
# https://docs.djangoproject.com/en/5.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Custom User Model
AUTH_USER_MODEL = 'users.User'

# Authentication Backends
AUTHENTICATION_BACKENDS = (
    'django.contrib.auth.backends.ModelBackend',
    'apps.auth.backends.RBACBackend',
    'guardian.backends.ObjectPermissionBackend',
)

# Default primary key field type
# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Data upload settings
# Increase limit for bulk inline editing (1000 items * ~10 fields = 10000+)
DATA_UPLOAD_MAX_NUMBER_FIELDS = 20000

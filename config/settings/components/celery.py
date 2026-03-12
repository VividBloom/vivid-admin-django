from config.settings.env import env

# Celery Configuration Options
CELERY_TIMEZONE = "Asia/Shanghai"
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 minutes
CELERY_BROKER_URL = env("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = "django-db"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"

# Task Routing
CELERY_TASK_ROUTES = {
    'apps.whisper.tasks.*': {'queue': 'whisper'},
    'apps.translation.tasks.*': {'queue': 'translation'},
    'apps.unwatermark.tasks.*': {'queue': 'unwatermark'},
}

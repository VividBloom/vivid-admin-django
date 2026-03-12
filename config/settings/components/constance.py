
from config.settings.env import env

# Constance Settings
CONSTANCE_BACKEND = 'constance.backends.redis.RedisBackend'
CONSTANCE_REDIS_CONNECTION = env('REDIS_URL')
CONSTANCE_CONFIG = {
    'SITE_NAME': ('Vivid Admin', '站点名称'),
    'SITE_DESCRIPTION': ('企业级后台管理系统', '站点描述'),
    'MAINTENANCE_MODE': (False, '维护模式'),
    'REGISTER_ENABLED': (True, '是否开放注册'),
    'MAX_UPLOAD_SIZE': (10485760, '最大上传限制(bytes)'),  # 10MB
}

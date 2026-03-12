
from datetime import timedelta

from constance import config
from django.conf import settings
from django.test import TestCase


class ConfigTests(TestCase):
    def test_essential_settings(self):
        """测试核心配置项是否存在且正确加载"""
        self.assertTrue(hasattr(settings, 'SECRET_KEY'))
        self.assertTrue(hasattr(settings, 'DATABASES'))
        self.assertTrue(hasattr(settings, 'CONSTANCE_CONFIG'))
        
        # 验证敏感信息不为空
        self.assertNotEqual(settings.SECRET_KEY, '')
        
        # 验证数据库配置
        db_conf = settings.DATABASES['default']
        self.assertTrue(db_conf['ENGINE'])
        # 在测试环境中，NAME可能是 :memory: 或者 test_db，只要不为空即可
        self.assertTrue(db_conf['NAME'])

    def test_constance_config(self):
        """测试动态配置热更新"""
        # 验证初始值 (我们在 settings.py 中定义的默认值)
        # 注意：如果是第一次运行，Redis中可能没有值，会使用默认值
        # 如果Redis中有残留值，可能会失败。但在测试环境中通常使用 clean db 或 mock redis。
        # 这里直接测试修改能否生效
        
        original_value = config.SITE_NAME
        
        # 修改配置
        new_name = 'Test Site Name Update'
        config.SITE_NAME = new_name
        
        # 验证修改生效
        self.assertEqual(config.SITE_NAME, new_name)
        
        # 恢复 (虽然测试后会回滚数据库，但 Redis 可能不会自动回滚，除非使用了 django-redis 的 mock 或测试专用的 redis db)
        # 为了保证测试隔离，最好在 tearDown 中清理，或者接受这个副作用（如果是本地开发环境）
        # 在 CI 中通常是全新的 Redis 实例
        config.SITE_NAME = original_value

    def test_jwt_settings(self):
        """测试JWT配置加载"""
        self.assertTrue(hasattr(settings, 'SIMPLE_JWT'))
        # 验证是timedelta对象
        self.assertIsInstance(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'], timedelta)
        self.assertIsInstance(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'], timedelta)

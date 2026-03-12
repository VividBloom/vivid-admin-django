
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.system.models import Config, OperationLog

User = get_user_model()

class SystemTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword123',
            email='test@example.com'
        )
        self.admin_user = User.objects.create_superuser(
            username='test_admin',
            password='adminpassword123',
            email='test_admin@example.com'
        )
        self.configs_url = '/api/system/configs/'

    def test_create_config(self):
        """测试创建系统配置"""
        self.client.force_authenticate(user=self.admin_user)
        data = {
            'key': 'site_name',
            'value': 'Vivid Admin',
            'description': '站点名称',
            'is_public': True
        }
        response = self.client.post(self.configs_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        res_json = response.json()
        self.assertEqual(res_json['data']['key'], 'site_name')
        
        # Verify DB
        self.assertTrue(Config.objects.filter(key='site_name').exists())

    def test_operation_log_middleware(self):
        """测试操作日志中间件"""
        # Clear existing logs
        OperationLog.objects.all().delete()
        
        # Use force_login to ensure session/middleware sees the user
        self.client.force_login(user=self.admin_user)
        # Perform an action (POST/PUT/DELETE, as GET is skipped by middleware)
        data = {
            'key': 'test_log',
            'value': 'test_log_val',
            'description': 'Test Log',
            'is_public': False
        }
        self.client.post(self.configs_url, data)
        
        # Check if log is created
        logs = OperationLog.objects.all()
        self.assertEqual(logs.count(), 1)
        log = logs.first()
        self.assertEqual(log.created_by, self.admin_user)
        self.assertEqual(log.method, 'POST')
        self.assertIn('/api/system/configs/', log.path)
        self.assertEqual(log.status_code, 201)

    def test_get_config_list(self):
        """测试获取配置列表"""
        Config.objects.create(key='test_key', value='test_value')
        # Use admin user because ConfigViewSet requires IsAdminUser
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(self.configs_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        res_json = response.json()
        self.assertGreaterEqual(len(res_json['data']['results']), 1)

    def test_dashboard_stats(self):
        """测试仪表盘统计"""
        self.client.force_authenticate(user=self.user)
        url = '/api/system/dashboard/stats/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        res_json = response.json()
        self.assertIn('user_count', res_json['data'])
        self.assertIn('article_count', res_json['data'])

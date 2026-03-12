
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()

class UserTests(APITestCase):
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
        self.login_url = '/api/auth/login/'
        self.users_url = '/api/users/'

    def test_login(self):
        """测试用户登录获取Token"""
        data = {
            'username': 'testuser',
            'password': 'testpassword123'
        }
        response = self.client.post(self.login_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        res_json = response.json()
        self.assertIn('access', res_json['data'])
        self.assertIn('refresh', res_json['data'])

    def test_get_user_list_unauthenticated(self):
        """测试未登录用户无法获取用户列表"""
        response = self.client.get(self.users_url)
        # Should be 401 or 403. Depending on DRF settings.
        # But wait, my custom exception handler might wrap it.
        # Standard DRF returns 401/403.
        # Custom handler wraps data.
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        # Exception handler wraps it, so response.data should have code/msg
        # But response.json() is safer
        res_json = response.json()
        self.assertEqual(res_json['code'], 401)

    def test_get_user_list_authenticated(self):
        """测试管理员用户获取用户列表"""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(self.users_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Custom response format check
        res_json = response.json()
        self.assertEqual(res_json['code'], 200)
        self.assertIsInstance(res_json['data']['results'], list)

    def test_get_user_list_forbidden(self):
        """测试普通用户无法获取用户列表"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.users_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_get_me(self):
        """测试获取当前用户信息"""
        self.client.force_authenticate(user=self.user)
        url = f'{self.users_url}me/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        res_json = response.json()
        self.assertEqual(res_json['data']['username'], self.user.username)

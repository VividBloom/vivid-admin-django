import json

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()

class APIFormatTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testformat', password='password123')
        self.client.force_authenticate(user=self.user)
        self.url = reverse('download-task-list')

    def test_json_format(self):
        """验证响应格式是否符合统一规范"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Parse JSON content
        content = json.loads(response.content)
        
        # Verify wrapper fields
        self.assertIn('code', content)
        self.assertIn('msg', content)
        self.assertIn('data', content)
        self.assertIn('timestamp', content)
        
        # Verify data structure (pagination)
        self.assertEqual(content['code'], 200)
        self.assertEqual(content['msg'], 'success')
        self.assertIn('results', content['data'])
        self.assertIn('count', content['data'])

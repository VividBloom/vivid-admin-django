from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.downloader.models import DownloadTask

User = get_user_model()

class DownloadTaskAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.other_user = User.objects.create_user(username='otheruser', password='password123')
        self.client.force_authenticate(user=self.user)
        self.task1 = DownloadTask.objects.create(
            bvid='BV12345678', 
            title='Test Video 1', 
            url='https://www.bilibili.com/video/BV12345678',
            created_by=self.user,
            updated_by=self.user
        )
        self.task2 = DownloadTask.objects.create(
            bvid='BV87654321', 
            title='Test Video 2', 
            url='https://www.bilibili.com/video/BV87654321',
            status='failed',
            created_by=self.user,
            updated_by=self.user
        )
        self.task3 = DownloadTask.objects.create(
            bvid='BV11111111', 
            title='Other User Video', 
            url='https://www.bilibili.com/video/BV11111111',
            created_by=self.other_user,
            updated_by=self.other_user
        )
        self.list_url = reverse('download-task-list')

    def test_list_tasks(self):
        """测试获取任务列表"""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should only see own tasks (2 tasks created by self.user)
        self.assertEqual(len(response.data['results']), 2)

    def test_create_task(self):
        """测试创建任务"""
        data = {'bvid': 'BV11223344'}
        with patch('apps.downloader.views.DownloaderService') as MockService:
            mock_service_instance = MockService.return_value
            mock_service_instance.process_task.return_value = None
            
            response = self.client.post(self.list_url, data)
            
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(DownloadTask.objects.count(), 4)
            # ordering is -created_time, so first() is the newest
            self.assertEqual(DownloadTask.objects.first().bvid, 'BV11223344')

    def test_filter_tasks(self):
        """测试过滤任务"""
        response = self.client.get(self.list_url, {'status': 'failed'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['bvid'], 'BV87654321')

    def test_search_tasks(self):
        """测试搜索任务"""
        # Search by unique BVID to avoid partial match ambiguity
        response = self.client.get(self.list_url, {'search': 'BV12345678'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['bvid'], 'BV12345678')

    def test_retry_task(self):
        """测试重试任务"""
        url = reverse('download-task-retry', args=[self.task2.id])
        with patch('apps.downloader.views.DownloaderService') as MockService:
            mock_service_instance = MockService.return_value
            mock_service_instance.process_task.return_value = None
            
            response = self.client.post(url)
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.task2.refresh_from_db()
            self.assertEqual(self.task2.status, 'pending')

    def test_unauthenticated_access(self):
        """测试未授权访问"""
        self.client.force_authenticate(user=None)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_permission(self):
        """测试编辑权限"""
        # Try to update own task -> OK
        url = reverse('download-task-detail', args=[self.task1.id])
        response = self.client.patch(url, {'title': 'New Title'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Try to update other user's task -> Not Found (filtered out by get_queryset)
        url = reverse('download-task-detail', args=[self.task3.id])
        response = self.client.patch(url, {'title': 'Hacked Title'})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

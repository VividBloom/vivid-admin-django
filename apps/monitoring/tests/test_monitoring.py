from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django_celery_results.models import TaskResult
from rest_framework import status
from rest_framework.test import APIClient

from apps.monitoring.services import CeleryMonitorService

User = get_user_model()

class MonitoringTests(TestCase):
    def setUp(self):
        # Create regular user
        self.user = User.objects.create_user(username='testuser', password='password')
        # Create admin user
        self.admin_user = User.objects.create_superuser(username='admin_test', password='password', email='admin_test@example.com')
        self.client = APIClient()
        # Clear cache
        cache.clear()

    def tearDown(self):
        cache.clear()

    @patch('apps.monitoring.services.app.control.inspect')
    def test_service_get_workers_status(self, mock_inspect):
        mock_inspector = MagicMock()
        mock_inspect.return_value = mock_inspector
        
        mock_inspector.active.return_value = {'worker1': [{'id': '1'}]}
        mock_inspector.reserved.return_value = {'worker1': []}
        mock_inspector.scheduled.return_value = {'worker1': []}
        mock_inspector.stats.return_value = {'worker1': {'pool': 'prefork'}}

        workers = CeleryMonitorService.get_workers_status()
        self.assertIn('worker1', workers)
        self.assertEqual(workers['worker1']['active_tasks'], 1)
        self.assertEqual(workers['worker1']['stats']['pool'], 'prefork')

    @patch('apps.monitoring.services.app.control.inspect')
    def test_service_get_queue_stats(self, mock_inspect):
        mock_inspector = MagicMock()
        mock_inspect.return_value = mock_inspector
        
        mock_inspector.active.return_value = {'worker1': [{'id': '1'}]}
        mock_inspector.reserved.return_value = {'worker1': [{'id': '2'}]}

        stats = CeleryMonitorService.get_queue_stats()
        self.assertEqual(stats['total_active'], 1)
        self.assertEqual(stats['total_reserved'], 1)

    def test_task_result_api(self):
        TaskResult.objects.create(task_id='123', status='SUCCESS', result='"Done"')
        
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get('/api/monitoring/tasks/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Assuming pagination is on, results are in 'results'
        if 'results' in response.data:
            self.assertEqual(len(response.data['results']), 1)
        else:
            self.assertEqual(len(response.data), 1)

    def test_worker_api_permission(self):
        # Regular user should be forbidden
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/monitoring/celery/workers/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Admin user should be allowed
        self.client.force_authenticate(user=self.admin_user)
        with patch('apps.monitoring.services.CeleryMonitorService.get_workers_status') as mock_method:
            mock_method.return_value = {}
            response = self.client.get('/api/monitoring/celery/workers/')
            self.assertEqual(response.status_code, status.HTTP_200_OK)

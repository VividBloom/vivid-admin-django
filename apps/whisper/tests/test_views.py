from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase

from apps.whisper.models import TranscriptionTask

User = get_user_model()

class TranscriptionTaskViewSetTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.client.force_authenticate(user=self.user)
        self.url = '/api/whisper/tasks/'

    @patch('apps.whisper.views.transcribe_video_task.delay')
    def test_create_task(self, mock_task_delay):
        video_content = b"fake video content"
        video_file = SimpleUploadedFile("test.mp4", video_content, content_type="video/mp4")
        
        data = {
            'video_file': video_file,
            'language': 'en'
        }
        
        response = self.client.post(self.url, data, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(TranscriptionTask.objects.count(), 1)
        task = TranscriptionTask.objects.first()
        self.assertEqual(task.original_filename, 'test.mp4')
        self.assertEqual(task.language, 'en')
        mock_task_delay.assert_called_once_with(task.id)

    @patch('apps.whisper.views.transcribe_video_task.delay')
    def test_upload_endpoint(self, mock_task_delay):
        video_content = b"fake video content"
        video_file = SimpleUploadedFile("test_upload.mp4", video_content, content_type="video/mp4")
        
        data = {
            'video_file': video_file,
            'language': 'en'
        }
        
        url = f'{self.url}upload/'
        response = self.client.post(url, data, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(TranscriptionTask.objects.filter(original_filename='test_upload.mp4').count(), 1)

    def test_list_tasks(self):
        TranscriptionTask.objects.create(
            original_filename='test1.mp4',
            created_by=self.user,
            updated_by=self.user
        )
        TranscriptionTask.objects.create(
            original_filename='test2.mp4',
            created_by=self.user,
            updated_by=self.user
        )
        
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)

    def test_get_task_status(self):
        task = TranscriptionTask.objects.create(
            original_filename='test.mp4',
            created_by=self.user,
            updated_by=self.user,
            status='pending'
        )
        
        url = f'{self.url}{task.id}/status/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'pending')

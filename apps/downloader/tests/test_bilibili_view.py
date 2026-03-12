from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()

class BilibiliViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testbili', password='password123')
        # We assume IsAuthenticated permission is active for this endpoint or session is required
        # If the view checks session, we need a session.
        self.client.force_authenticate(user=self.user)
        self.url = reverse('bilibili-download')
        self.callback_url = reverse('bilibili-callback')
        
        # Patch throttle to avoid 429 during tests
        patcher = patch('apps.downloader.throttles.BilibiliAPIThrottle.allow_request', return_value=True)
        self.mock_allow_request = patcher.start()
        self.addCleanup(patcher.stop)

    def test_invalid_url(self):
        """测试非法URL"""
        response = self.client.post(self.url, {'url': 'https://www.google.com'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('apps.downloader.utils.BilibiliAPI.check_login_status')
    def test_not_logged_in_redirect(self, mock_check_login):
        """测试未登录跳转"""
        mock_check_login.return_value = False
        
        response = self.client.post(self.url, {'url': 'https://www.bilibili.com/video/BV1xx411c7mD'})
        self.assertEqual(response.status_code, status.HTTP_302_FOUND)
        self.assertIn('passport.bilibili.com/login', response['Location'])
        
        # Verify pending url in session
        session = self.client.session
        self.assertEqual(session.get('bilibili_pending_url'), 'https://www.bilibili.com/video/BV1xx411c7mD')

    @patch('apps.downloader.views.DownloaderService')
    @patch('apps.downloader.views.threading.Thread')
    @patch('apps.downloader.utils.BilibiliAPI.check_login_status')
    def test_create_download_task(self, mock_check_login, mock_thread, mock_service):
        """测试创建下载任务"""
        mock_check_login.return_value = True
        
        # Make thread run the target immediately
        def side_effect(target, **kwargs):
            target()
            return MagicMock()
        mock_thread.side_effect = side_effect
        
        # Simulate session cookies
        session = self.client.session
        session['SESSDATA'] = 'fake_sessdata'
        session.save()
        
        response = self.client.post(self.url, {'url': 'https://www.bilibili.com/video/BV1xx411c7mD'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('id', response.data)
        self.assertEqual(response.data['bvid'], 'BV1xx411c7mD')
        self.assertEqual(response.data['status'], 'pending')
        
        # Verify Service triggered
        mock_service.assert_called_with(sess_data='fake_sessdata')
        self.assertTrue(mock_thread.called)
        
        # Verify service.process_task called
        mock_service.return_value.process_task.assert_called_with('BV1xx411c7mD')

    def test_security_headers(self):
        """测试安全头"""
        # Test 400 response header
        response = self.client.post(self.url, {'url': 'https://www.google.com'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.headers['X-Robots-Tag'], 'noindex, nofollow')
        
        # Test 200 response header (simulated via callback view)
        response = self.client.get(self.callback_url)
        self.assertEqual(response.headers['X-Robots-Tag'], 'noindex, nofollow')

    @patch('apps.downloader.utils.BilibiliAPI.exchange_oauth_code')
    def test_callback_flow(self, mock_exchange):
        """测试回调流程"""
        mock_exchange.return_value = {
            'code': 0,
            'data': {
                'SESSDATA': 'new_sessdata',
                'bili_jct': 'new_jct',
                'DedeUserID': '12345',
                'expires_in': 3600
            }
        }
        
        # Set pending url
        session = self.client.session
        session['bilibili_pending_url'] = 'https://www.bilibili.com/video/BV1xx411c7mD'
        session.save()
        
        response = self.client.get(self.callback_url, {'code': 'auth_code_123'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['action'], 'retry_pending_url')
        self.assertEqual(response.data['url'], 'https://www.bilibili.com/video/BV1xx411c7mD')
        
        # Verify session updated
        session = self.client.session
        self.assertEqual(session.get('SESSDATA'), 'new_sessdata')

    @patch('apps.downloader.utils.BilibiliAPI.check_login_status')
    @patch('apps.downloader.models.DownloadTask.objects.get_or_create')
    def test_api_error_handling(self, mock_get_or_create, mock_check_login):
        """测试异常处理"""
        mock_check_login.return_value = True
        # Force exception in the view (e.g. during DB operation)
        mock_get_or_create.side_effect = Exception("DB Error")
        
        session = self.client.session
        session['SESSDATA'] = 'fake_sessdata'
        session.save()
        
        response = self.client.post(self.url, {'url': 'https://www.bilibili.com/video/BV1xx411c7mD'})
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)

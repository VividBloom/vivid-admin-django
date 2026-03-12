
import os
import shutil
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

from django.test import TestCase

from apps.downloader.models import DownloadTask
from apps.downloader.services import DownloaderService


class DownloaderServiceTest(TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.bvid = 'BV1xx411c7mD'
        self.url = f'https://www.bilibili.com/video/{self.bvid}'
        # Create initial task
        self.task = DownloadTask.objects.create(bvid=self.bvid, url=self.url, status='pending')

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    @patch('apps.downloader.services.BilibiliAPI')
    @patch('apps.downloader.services.subprocess.run')
    def test_process_task_success(self, mock_subprocess, MockBilibiliAPI):
        # Setup mocks
        mock_api = MockBilibiliAPI.return_value
        mock_api.get_video_info.return_value = {'title': 'Test Video', 'cid': 12345}
        mock_api.get_play_url.return_value = {
            'dash': {
                'video': [{'bandwidth': 1000, 'baseUrl': 'http://video.url'}],
                'audio': [{'bandwidth': 1000, 'baseUrl': 'http://audio.url'}]
            }
        }
        mock_api.get_file_size.return_value = 1024
        mock_api.download_chunk.return_value = b'data'
        
        # Mock subprocess (ffmpeg) success and side effect to create output file
        def side_effect(*args, **kwargs):
            # args[0] is the command list: ['ffmpeg', '-y', '-i', ..., output_path]
            cmd = args[0]
            output_path = cmd[-1]
            with open(output_path, 'wb') as f:
                f.write(b'merged_content')
            return MagicMock(returncode=0)
            
        mock_subprocess.side_effect = side_effect

        # Initialize service with temp dir
        service = DownloaderService(output_dir=self.temp_dir)
        
        # We need to mock _download_stream because it does multithreading and file writing which is complex to mock with open
        # Or we can just let it run if we mock api.download_chunk and api.get_file_size correctly.
        # However, _download_stream calls open(path, 'wb'). Since we use a real temp dir, this is fine.
        
        # We also need to mock _merge_streams because it calls ffmpeg.
        # Actually, _merge_streams calls subprocess.run which is mocked.
        # But _merge_streams expects video_path and audio_path to exist.
        # Our _download_stream will create them because we mocked download_chunk to return b'data'.
        
        # Execute
        result = service.process_task(self.bvid)

        # Assertions
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, 'completed')
        self.assertEqual(self.task.title, 'Test Video')
        self.assertEqual(self.task.progress, 100)
        # File size will be 0 because we mocked subprocess and didn't actually create the merged file
        # We should create the merged file in the test or mock the result check
        
        # Let's check if the file path is correct
        # Implementation allows spaces in filename
        expected_path = Path(self.temp_dir) / f"Test Video_{self.bvid}.mp4"
        self.assertEqual(self.task.file_path, str(expected_path))
        
        # Verify file size (length of b'merged_content' is 14)
        self.assertEqual(self.task.file_size, 14)
        
        # Verify API calls
        mock_api.get_video_info.assert_called_with(self.bvid)
        mock_api.get_play_url.assert_called()

    @patch('apps.downloader.services.BilibiliAPI')
    def test_process_task_deduplication(self, MockBilibiliAPI):
        # Setup existing completed task
        task = DownloadTask.objects.create(
            bvid='BV12345678', 
            status='completed', 
            file_path=os.path.join(self.temp_dir, 'Existing.mp4'),
            title='Existing'
        )
        # Create dummy file
        with open(task.file_path, 'w') as f:
            f.write('dummy')
            
        service = DownloaderService(output_dir=self.temp_dir)
        
        # Execute
        result = service.process_task('BV12345678')
            
        self.assertEqual(result, task.file_path)
        # Should not call API if deduplicated
        MockBilibiliAPI.return_value.get_video_info.assert_not_called()

    @patch('apps.downloader.services.BilibiliAPI')
    def test_process_task_failure(self, MockBilibiliAPI):
        # Setup failure
        mock_api = MockBilibiliAPI.return_value
        mock_api.get_video_info.side_effect = Exception("API Error")

        service = DownloaderService(output_dir=self.temp_dir)

        # Execute
        with self.assertRaises(Exception):
            service.process_task(self.bvid)

        # Assertions
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, 'failed')
        self.assertIn("API Error", self.task.error_message)

    @patch('apps.downloader.services.BilibiliAPI')
    @patch('apps.downloader.services.time.sleep') # Skip sleep
    def test_download_chunk_retry(self, mock_sleep, MockBilibiliAPI):
        service = DownloaderService(output_dir=self.temp_dir)
        api_instance = MockBilibiliAPI.return_value
        
        # Fail 2 times, succeed on 3rd
        api_instance.download_chunk.side_effect = [Exception("Fail 1"), Exception("Fail 2"), b'data']

        # Create dummy file for read/write
        test_file = Path(self.temp_dir) / 'test.tmp'
        with open(test_file, 'wb') as f:
            f.truncate(100) # Pre-allocate

        service._download_chunk_with_retry('http://url', 0, 99, test_file)
        
        self.assertEqual(api_instance.download_chunk.call_count, 3)

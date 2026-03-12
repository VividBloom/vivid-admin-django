import concurrent.futures
import logging
import os
import subprocess
import threading
import time
from pathlib import Path

from django.conf import settings
from django.db import transaction

from .models import DownloadTask
from .utils import BilibiliAPI

logger = logging.getLogger(__name__)

class DownloaderService:
    CHUNK_SIZE = 1024 * 1024 * 2  # 2MB chunks
    MAX_WORKERS = 5
    MAX_RETRIES = 3
    RATE_LIMIT = 1024 * 1024  # 1MB/s
    
    def __init__(self, output_dir=None, sess_data=None):
        self.output_dir = Path(output_dir) if output_dir else Path(settings.MEDIA_ROOT) / 'downloads'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.api = BilibiliAPI(sess_data=sess_data)
        self._file_lock = threading.Lock()

    def process_task(self, bvid):
        """主流程：获取信息 -> 解析地址 -> 下载流 -> 合并"""
        # Check existing task
        task, created = DownloadTask.objects.get_or_create(bvid=bvid)
        
        # Deduplication: If completed and file exists, return immediately
        if not created and task.status == 'completed' and task.file_path and os.path.exists(task.file_path):
            logger.info(f"Task already completed: {task.file_path}")
            return task.file_path
            
        # Reset task state
        task.status = 'processing'
        task.progress = 0
        task.error_message = ''
        task.save()
        
        try:
            # 1. 获取视频信息
            info = self.api.get_video_info(bvid)
            title = info['title']
            cid = info['cid']
            task.title = title
            task.save()
            
            logger.info(f"Start processing: {title} ({bvid})")

            # 2. 获取播放地址 (Dash)
            play_data = self.api.get_play_url(bvid, cid)
            dash = play_data.get('dash')
            if not dash:
                raise Exception("No DASH stream found.")

            # 选择最高清晰度视频和音频
            video_stream = sorted(dash['video'], key=lambda x: x['bandwidth'], reverse=True)[0]
            audio_stream = sorted(dash['audio'], key=lambda x: x['bandwidth'], reverse=True)[0]
            
            video_url = video_stream['baseUrl']
            audio_url = audio_stream['baseUrl']
            
            # 3. 下载流
            video_path = self.output_dir / f"{bvid}_video.m4s"
            audio_path = self.output_dir / f"{bvid}_audio.m4s"
            
            self._download_stream(video_url, video_path, task, "Video")
            self._download_stream(audio_url, audio_path, task, "Audio")

            # 4. 合并
            # 清理文件名中的非法字符
            safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '.', '_', '-')]).strip()
            output_filename = f"{safe_title}_{bvid}.mp4"
            final_path = self.output_dir / output_filename
            
            self._merge_streams(video_path, audio_path, final_path)
            
            # 5. 清理临时文件
            if video_path.exists(): video_path.unlink()
            if audio_path.exists(): audio_path.unlink()

            with transaction.atomic():
                task.status = 'completed'
                task.file_path = str(final_path)
                task.file_size = final_path.stat().st_size
                task.progress = 100
                task.save()
            
            logger.info(f"Task completed: {final_path}")
            return str(final_path)

        except Exception as e:
            logger.error(f"Task failed: {e}")
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
            raise

    def _download_stream(self, url, path, task, label):
        """分片多线程下载"""
        file_size = self.api.get_file_size(url)
        if path.exists() and path.stat().st_size == file_size:
            logger.info(f"{label} already downloaded.")
            return

        chunks = []
        # Calculate chunks
        for start in range(0, file_size, self.CHUNK_SIZE):
            end = min(start + self.CHUNK_SIZE - 1, file_size - 1)
            chunks.append((start, end))

        # 创建临时文件用于写入
        with open(path, 'wb') as f:
            f.truncate(file_size)

        downloaded_bytes = 0
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.MAX_WORKERS) as executor:
            futures = []
            for start, end in chunks:
                futures.append(executor.submit(self._download_chunk_with_retry, url, start, end, path))
            
            for future in concurrent.futures.as_completed(futures):
                try:
                    result_len = future.result()
                    downloaded_bytes += result_len
                    # 更新进度 (简单打印)
                    logger.info(f"{label} progress: {downloaded_bytes}/{file_size}")
                except Exception as e:
                    logger.error(f"Chunk download failed: {e}")
                    raise

    def _download_chunk_with_retry(self, url, start, end, path):
        """下载单个分片并写入指定位置"""
        for attempt in range(self.MAX_RETRIES):
            try:
                content = self.api.download_chunk(url, start, end)
                # 限速模拟 (Wait time = size / rate)
                time.sleep(len(content) / self.RATE_LIMIT)
                
                # 写入文件指定位置 (使用锁确保安全)
                with self._file_lock:
                    with open(path, 'r+b') as f:
                        f.seek(start)
                        f.write(content)
                return len(content)
            except Exception as e:
                logger.warning(f"Chunk retry {attempt+1}/{self.MAX_RETRIES} failed: {e}")
                if attempt == self.MAX_RETRIES - 1:
                    raise

    def _merge_streams(self, video_path, audio_path, output_path):
        """使用 FFmpeg 合并"""
        cmd = [
            'ffmpeg', '-y',
            '-i', str(video_path),
            '-i', str(audio_path),
            '-c', 'copy',
            str(output_path)
        ]
        logger.info(f"Merging: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"FFmpeg merge failed: {result.stderr}")

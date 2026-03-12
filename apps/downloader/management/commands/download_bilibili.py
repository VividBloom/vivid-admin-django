import logging

from django.core.management.base import BaseCommand

from apps.downloader.services import DownloaderService


class Command(BaseCommand):
    help = 'Download video from Bilibili'

    def add_arguments(self, parser):
        parser.add_argument('bvid', type=str, help='Bilibili Video ID (e.g., BV11XhozwEja)')
        parser.add_argument('--sess-data', type=str, help='SESSDATA cookie for high quality', default=None)
        parser.add_argument('--output', type=str, help='Output directory', default=None)

    def handle(self, *args, **options):
        bvid = options['bvid']
        sess_data = options['sess_data']
        output_dir = options['output']

        self.stdout.write(f"Starting download for {bvid}...")
        
        service = DownloaderService(output_dir=output_dir, sess_data=sess_data)
        
        try:
            path = service.process_task(bvid)
            self.stdout.write(self.style.SUCCESS(f"Successfully downloaded to: {path}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Download failed: {e}"))

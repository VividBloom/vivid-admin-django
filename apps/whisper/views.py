import os

from django.conf import settings
from django.http import FileResponse
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import TranscriptionTask
from .serializers import (TranscriptionTaskCreateSerializer,
                          TranscriptionTaskSerializer)
from .tasks import transcribe_video_task


class TranscriptionTaskViewSet(viewsets.ModelViewSet):
    """
    转写任务视图集
    """
    queryset = TranscriptionTask.objects.all().order_by('-created_time')
    serializer_class = TranscriptionTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['create', 'upload_video']:
            return TranscriptionTaskCreateSerializer
        return TranscriptionTaskSerializer

    def perform_create(self, serializer):
        task = serializer.save()
        # 触发 Celery 任务
        transcribe_video_task.delay(task.id)

    @action(detail=False, methods=['post'], url_path='upload')
    def upload_video(self, request):
        """
        Custom upload endpoint to match doc requirement /api/whisper/tasks/upload/
        Maps to create action internally.
        """
        # We need to manually initialize the serializer with request.data
        # Note: parser_classes=[] allows using the ViewSet's default parsers (MultiPartParser)
        # But @action might override something, usually it inherits.
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        """查询任务状态"""
        task = self.get_object()
        serializer = self.get_serializer(task)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def download_subtitle(self, request, pk=None):
        """下载字幕文件"""
        task = self.get_object()
        lang = request.query_params.get('lang', 'bilingual')
        
        file_path = None
        if lang == 'cn':
            file_path = task.subtitle_cn
        elif lang == 'en':
            file_path = task.subtitle_en
        else:
            file_path = task.subtitle_bilingual
            
        if not file_path:
            return Response({'error': 'Subtitle not found'}, status=status.HTTP_404_NOT_FOUND)
            
        # Ensure path is safe and exists
        full_path = os.path.join(settings.MEDIA_ROOT, file_path)
        if not os.path.exists(full_path):
            return Response({'error': 'File not found on server'}, status=status.HTTP_404_NOT_FOUND)
            
        return FileResponse(open(full_path, 'rb'), as_attachment=True, filename=os.path.basename(file_path))

    @action(detail=False, methods=['get'])
    def languages(self, request):
        """获取支持语言列表"""
        # Simplified list for now
        languages = [
            {"code": "auto", "name": "Auto Detect"},
            {"code": "en", "name": "English"},
            {"code": "zh", "name": "Chinese"},
            {"code": "ja", "name": "Japanese"},
            {"code": "ko", "name": "Korean"},
            {"code": "fr", "name": "French"},
            {"code": "de", "name": "German"},
            {"code": "es", "name": "Spanish"},
            {"code": "ru", "name": "Russian"},
        ]
        return Response(languages)

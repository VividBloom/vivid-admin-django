from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Glossary, LLMConfig, TranslationTask
from .serializers import (BatchTranslationRequestSerializer,
                          GlossarySerializer, LLMConfigSerializer,
                          TranslationRequestSerializer,
                          TranslationTaskSerializer)
from .services import TranslationService
from .tasks import translate_text_task


class TranslationTaskViewSet(viewsets.ModelViewSet):
    queryset = TranslationTask.objects.all().order_by('-created_time')
    serializer_class = TranslationTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['post'], url_path='text')
    def translate_text(self, request):
        serializer = TranslationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        
        async_mode = data.get('async_mode', False)
        text = data['text']
        source_lang = data.get('source_lang', 'auto')
        target_lang = data.get('target_lang', 'en')
        model_name = data.get('model')
        
        config = None
        if model_name:
            config = LLMConfig.objects.filter(name=model_name, is_active=True).first()
        
        if not config:
            config = LLMConfig.objects.filter(is_active=True).first()
            
        if not config:
            return Response({'error': 'No active LLM configuration found'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        if async_mode:
            task = TranslationTask.objects.create(
                text=text,
                source_lang=source_lang,
                target_lang=target_lang,
                llm_config=config,
                status=TranslationTask.Status.PENDING,
                # created_by will be set by BaseAuditModel if middleware works
            )
            translate_text_task.delay(task.id)
            return Response({
                'task_id': task.id,
                'status': 'pending',
                'message': 'Translation task created successfully.'
            }, status=status.HTTP_202_ACCEPTED)
        else:
            try:
                result = TranslationService.translate(text, source_lang, target_lang, config)
                return Response({
                    'original_text': text,
                    'translated_text': result,
                    'source_lang': source_lang,
                    'target_lang': target_lang
                })
            except Exception as e:
                return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'], url_path='batch')
    def batch_translate(self, request):
        serializer = BatchTranslationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        
        texts = data['texts']
        source_lang = data.get('source_lang', 'auto')
        target_lang = data.get('target_lang', 'en')
        model_name = data.get('model')
        
        config = None
        if model_name:
            config = LLMConfig.objects.filter(name=model_name, is_active=True).first()
        if not config:
            config = LLMConfig.objects.filter(is_active=True).first()
            
        if not config:
             return Response({'error': 'No active LLM configuration found'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        tasks = []
        for text in texts:
            task = TranslationTask.objects.create(
                text=text,
                source_lang=source_lang,
                target_lang=target_lang,
                llm_config=config,
                status=TranslationTask.Status.PENDING,
                # created_by will be set by BaseAuditModel
            )
            translate_text_task.delay(task.id)
            tasks.append(task.id)
            
        return Response({
            'message': f'Created {len(tasks)} translation tasks',
            'task_ids': tasks
        }, status=status.HTTP_202_ACCEPTED)

class GlossaryViewSet(viewsets.ModelViewSet):
    queryset = Glossary.objects.all()
    serializer_class = GlossarySerializer
    permission_classes = [permissions.IsAuthenticated]

class LLMConfigViewSet(viewsets.ModelViewSet):
    queryset = LLMConfig.objects.all()
    serializer_class = LLMConfigSerializer
    permission_classes = [permissions.IsAdminUser]

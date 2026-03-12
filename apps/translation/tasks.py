import logging
import traceback

from celery import shared_task

from .models import LLMConfig, TranslationTask
from .services import TranslationService

logger = logging.getLogger(__name__)

@shared_task(bind=True, queue='translation')
def translate_text_task(self, task_id):
    try:
        task = TranslationTask.objects.get(id=task_id)
        task.status = TranslationTask.Status.PROCESSING
        task.save()
        
        logger.info(f"Starting translation task {task_id}")
        
        # Use task's config or default
        config = task.llm_config
        if not config:
            config = LLMConfig.objects.filter(is_active=True).first()
            if not config:
                raise Exception("No active LLM configuration found")
        
        result_text = TranslationService.translate(
            text=task.text,
            source_lang=task.source_lang,
            target_lang=task.target_lang,
            config=config
        )
        
        task.result = result_text
        task.status = TranslationTask.Status.COMPLETED
        task.save()
        logger.info(f"Translation task {task_id} completed")
        
    except Exception as e:
        logger.error(f"Translation task {task_id} failed: {e}")
        traceback.print_exc()
        try:
            task = TranslationTask.objects.get(id=task_id)
            task.status = TranslationTask.Status.FAILED
            task.error_message = str(e)
            task.save()
        except TranslationTask.DoesNotExist:
            pass

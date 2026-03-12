from celery import shared_task
from django.db import transaction

from .models import WatermarkRemovalTask
from .services import WatermarkRemovalService


@shared_task(bind=True)
def remove_watermark_task(self, task_id: str):
    with transaction.atomic():
        task = WatermarkRemovalTask.objects.select_for_update().get(id=task_id)
        if task.status == WatermarkRemovalTask.Status.CANCELED:
            return {"status": "canceled"}
        task.celery_task_id = self.request.id or ""
        task.save(update_fields=["celery_task_id", "updated_time"])

    WatermarkRemovalService.process_task(task_id)
    return {"status": "completed"}


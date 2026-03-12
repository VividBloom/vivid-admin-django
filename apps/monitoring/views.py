from django_celery_results.models import TaskResult
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .serializers import TaskResultSerializer
from .services import CeleryMonitorService


class CeleryMonitorViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsAdminUser]

    @action(detail=False, methods=['get'])
    def workers(self, request):
        data = CeleryMonitorService.get_workers_status()
        return Response(data)

    @action(detail=False, methods=['get'])
    def queue_stats(self, request):
        data = CeleryMonitorService.get_queue_stats()
        return Response(data)

class TaskResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TaskResult.objects.all().order_by('-date_done')
    serializer_class = TaskResultSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filterset_fields = ['status', 'task_name', 'worker']
    search_fields = ['task_id', 'task_name', 'result']

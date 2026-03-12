from __future__ import annotations

from celery import current_app
from django.http import FileResponse
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .models import WatermarkRemovalTask
from .permissions import IsOwnerOrAdmin
from .serializers import (WatermarkRemovalTaskCreateSerializer,
                          WatermarkRemovalTaskSerializer)
from .services import WatermarkRemovalService
from .tasks import remove_watermark_task
from .throttles import (UnwatermarkCreateAnonThrottle,
                        UnwatermarkCreateUserThrottle,
                        UnwatermarkStatusUserThrottle)


class WatermarkRemovalTaskViewSet(viewsets.ModelViewSet):
    queryset = WatermarkRemovalTask.objects.all().order_by("-created_time")
    serializer_class = WatermarkRemovalTaskSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]
    parser_classes = [MultiPartParser, FormParser]
    throttle_classes = [UnwatermarkStatusUserThrottle]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status", "mode", "algorithm"]
    search_fields = ["original_filename", "error_message", "error_code"]
    ordering_fields = ["created_time", "updated_time", "progress", "processing_ms"]
    ordering = ["-created_time"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, "user", None)
        if user and (user.is_staff or user.is_superuser):
            return qs
        if user and user.is_authenticated:
            return qs.filter(created_by=user)
        return qs.none()

    def get_serializer_class(self):
        if self.action == "create":
            return WatermarkRemovalTaskCreateSerializer
        return WatermarkRemovalTaskSerializer

    def get_throttles(self):
        if self.action == "create":
            if self.request.user and self.request.user.is_authenticated:
                return [UnwatermarkCreateUserThrottle()]
            return [UnwatermarkCreateAnonThrottle()]
        return super().get_throttles()

    @extend_schema(
        summary="创建去水印任务（同步/异步）",
        parameters=[
            OpenApiParameter(
                name="mode",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description="sync 或 async（默认 async）",
            ),
            OpenApiParameter(
                name="algorithm",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description="auto / corner_logo / text / full_scene（默认 auto）",
            ),
        ],
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task: WatermarkRemovalTask = serializer.save()

        if task.mode == WatermarkRemovalTask.Mode.SYNC:
            WatermarkRemovalService.process_task(task.id)
            task.refresh_from_db()
            out = WatermarkRemovalTaskSerializer(task, context={"request": request})
            headers = self.get_success_headers(out.data)
            return Response(out.data, status=status.HTTP_201_CREATED, headers=headers)

        async_result = remove_watermark_task.delay(str(task.id))
        WatermarkRemovalTask.objects.filter(id=task.id).update(celery_task_id=async_result.id)
        out = WatermarkRemovalTaskSerializer(task, context={"request": request})
        headers = self.get_success_headers(out.data)
        return Response(out.data, status=status.HTTP_202_ACCEPTED, headers=headers)

    @extend_schema(summary="查询任务状态与进度")
    @action(detail=True, methods=["get"])
    def status(self, request, pk=None):
        task = self.get_object()
        out = WatermarkRemovalTaskSerializer(task, context={"request": request})
        return Response(out.data)

    @extend_schema(summary="下载处理后的无水印图片")
    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        task = self.get_object()
        if task.status != WatermarkRemovalTask.Status.COMPLETED or not task.output_image:
            return Response({"detail": "任务未完成或无输出文件"}, status=status.HTTP_409_CONFLICT)
        f = task.output_image.open("rb")
        return FileResponse(f, as_attachment=True, filename=f"{task.id}.png")

    @extend_schema(summary="取消任务（仅对未完成任务有效）")
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        task = self.get_object()
        if task.status in {WatermarkRemovalTask.Status.COMPLETED, WatermarkRemovalTask.Status.FAILED}:
            return Response({"detail": "任务已结束，无法取消"}, status=status.HTTP_409_CONFLICT)
        if task.status == WatermarkRemovalTask.Status.CANCELED:
            return Response(WatermarkRemovalTaskSerializer(task, context={"request": request}).data)

        if task.celery_task_id:
            current_app.control.revoke(task.celery_task_id, terminate=True, signal="SIGTERM")
        task.mark_canceled()
        return Response(WatermarkRemovalTaskSerializer(task, context={"request": request}).data)

    @extend_schema(summary="队列状态（管理员）")
    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated, IsAdminUser])
    def queue_stats(self, request):
        insp = current_app.control.inspect()
        active = insp.active() or {}
        reserved = insp.reserved() or {}
        scheduled = insp.scheduled() or {}
        return Response(
            {
                "active": {k: len(v or []) for k, v in active.items()},
                "reserved": {k: len(v or []) for k, v in reserved.items()},
                "scheduled": {k: len(v or []) for k, v in scheduled.items()},
            }
        )


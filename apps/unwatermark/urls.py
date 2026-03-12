from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import WatermarkRemovalTaskViewSet

router = DefaultRouter()
router.register(r"tasks", WatermarkRemovalTaskViewSet, basename="unwatermark-tasks")

urlpatterns = [
    path("", include(router.urls)),
]


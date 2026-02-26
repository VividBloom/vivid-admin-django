from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CeleryMonitorViewSet, TaskResultViewSet

router = DefaultRouter()
router.register(r'celery', CeleryMonitorViewSet, basename='celery')
router.register(r'tasks', TaskResultViewSet, basename='task-results')

urlpatterns = [
    path('', include(router.urls)),
]

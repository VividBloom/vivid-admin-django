from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import TranscriptionTaskViewSet

router = DefaultRouter()
router.register(r'tasks', TranscriptionTaskViewSet, basename='transcription-task')

urlpatterns = [
    path('', include(router.urls)),
]

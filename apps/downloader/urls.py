from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DownloadTaskViewSet, BilibiliDownloadView, BilibiliCallbackView

router = DefaultRouter()
# Register at the root to match /api/downloads/ URL structure when included
router.register(r'', DownloadTaskViewSet, basename='download-task')

urlpatterns = [
    # Bilibili parsing endpoints
    path('bilibili/', BilibiliDownloadView.as_view(), name='bilibili-download'),
    path('bilibili/callback/', BilibiliCallbackView.as_view(), name='bilibili-callback'),
    
    # Task management endpoints
    path('', include(router.urls)),
]


from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ConfigViewSet, DictViewSet, DictItemViewSet, OperationLogViewSet, DashboardViewSet

router = DefaultRouter()
router.register(r'configs', ConfigViewSet)
router.register(r'dicts', DictViewSet)
router.register(r'dict-items', DictItemViewSet)
router.register(r'logs', OperationLogViewSet)
router.register(r'dashboard', DashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
]

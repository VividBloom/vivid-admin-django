from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import GlossaryViewSet, LLMConfigViewSet, TranslationTaskViewSet

router = DefaultRouter()
router.register(r'tasks', TranslationTaskViewSet)
router.register(r'glossary', GlossaryViewSet)
router.register(r'configs', LLMConfigViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

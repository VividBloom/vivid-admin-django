from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TranslationTaskViewSet, GlossaryViewSet, LLMConfigViewSet

router = DefaultRouter()
router.register(r'tasks', TranslationTaskViewSet)
router.register(r'glossary', GlossaryViewSet)
router.register(r'configs', LLMConfigViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

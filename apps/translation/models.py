import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models import BaseAuditModel


class LLMConfig(BaseAuditModel):
    class Provider(models.TextChoices):
        OLLAMA = 'ollama', 'Ollama'
        VLLM = 'vllm', 'vLLM'
        OPENAI = 'openai', 'OpenAI'

    name = models.CharField(_('配置名称'), max_length=50, unique=True)
    provider = models.CharField(_('服务提供商'), max_length=20, choices=Provider.choices, default=Provider.OLLAMA)
    base_url = models.URLField(_('API地址'), help_text=_('例如: http://localhost:11434/v1'))
    model_name = models.CharField(_('模型名称'), max_length=100, help_text=_('例如: qwen:7b, llama3'))
    api_key = models.CharField(_('API Key'), max_length=255, blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)

    class Meta:
        verbose_name = _('LLM配置')
        verbose_name_plural = verbose_name
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.name} ({self.provider})"

class Glossary(BaseAuditModel):
    source_term = models.CharField(_('源术语'), max_length=255)
    target_term = models.CharField(_('目标术语'), max_length=255)
    source_lang = models.CharField(_('源语言'), max_length=10, default='en')
    target_lang = models.CharField(_('目标语言'), max_length=10, default='zh')
    domain = models.CharField(_('领域'), max_length=50, blank=True, null=True, help_text=_('例如: tech, medical'))
    is_active = models.BooleanField(_('是否启用'), default=True)

    class Meta:
        verbose_name = _('术语库')
        verbose_name_plural = verbose_name
        unique_together = ['source_term', 'source_lang', 'target_lang', 'domain']
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.source_term} -> {self.target_term}"

class TranslationCache(models.Model):
    source_hash = models.CharField(_('源文本哈希'), max_length=32, unique=True, db_index=True)
    source_text = models.TextField(_('源文本'))
    target_text = models.TextField(_('目标文本'))
    source_lang = models.CharField(_('源语言'), max_length=10)
    target_lang = models.CharField(_('目标语言'), max_length=10)
    model_name = models.CharField(_('模型名称'), max_length=100)
    created_time = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_time = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('翻译缓存')
        verbose_name_plural = verbose_name
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.source_lang}->{self.target_lang}: {self.source_text[:20]}..."

class TranslationTask(BaseAuditModel):
    class Status(models.TextChoices):
        PENDING = 'pending', _('等待中')
        PROCESSING = 'processing', _('处理中')
        COMPLETED = 'completed', _('已完成')
        FAILED = 'failed', _('失败')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    text = models.TextField(_('待翻译文本'))
    source_lang = models.CharField(_('源语言'), max_length=10, default='auto')
    target_lang = models.CharField(_('目标语言'), max_length=10, default='en')
    llm_config = models.ForeignKey(LLMConfig, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('LLM配置'))
    status = models.CharField(_('状态'), max_length=20, choices=Status.choices, default=Status.PENDING)
    result = models.TextField(_('翻译结果'), blank=True, null=True)
    error_message = models.TextField(_('错误信息'), blank=True, null=True)
    
    class Meta:
        verbose_name = _('翻译任务')
        verbose_name_plural = verbose_name
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.id} ({self.status})"

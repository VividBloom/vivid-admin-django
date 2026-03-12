from django.contrib import admin

from .models import Glossary, LLMConfig, TranslationCache, TranslationTask


@admin.register(LLMConfig)
class LLMConfigAdmin(admin.ModelAdmin):
    list_display = ('name', 'provider', 'base_url', 'is_active', 'created_time')
    list_filter = ('provider', 'is_active')
    search_fields = ('name', 'base_url')

@admin.register(Glossary)
class GlossaryAdmin(admin.ModelAdmin):
    list_display = ('source_term', 'target_term', 'source_lang', 'target_lang', 'is_active')
    list_filter = ('source_lang', 'target_lang', 'is_active')
    search_fields = ('source_term', 'target_term')

@admin.register(TranslationTask)
class TranslationTaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'short_text', 'source_lang', 'target_lang', 'status', 'created_time')
    list_filter = ('status', 'source_lang', 'target_lang')
    search_fields = ('text', 'result', 'error_message')
    readonly_fields = ('result', 'error_message', 'created_by', 'updated_by')

    def short_text(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    short_text.short_description = 'Text'

@admin.register(TranslationCache)
class TranslationCacheAdmin(admin.ModelAdmin):
    list_display = ('short_source', 'short_target', 'source_lang', 'target_lang', 'model_name', 'created_time')
    list_filter = ('source_lang', 'target_lang', 'model_name')
    search_fields = ('source_text', 'target_text')
    readonly_fields = ('source_hash', 'source_text', 'target_text', 'source_lang', 'target_lang', 'model_name')

    def short_source(self, obj):
        return obj.source_text[:30] + '...' if len(obj.source_text) > 30 else obj.source_text
    
    def short_target(self, obj):
        return obj.target_text[:30] + '...' if len(obj.target_text) > 30 else obj.target_text

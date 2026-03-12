from rest_framework import serializers

from .models import Glossary, LLMConfig, TranslationCache, TranslationTask


class LLMConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = LLMConfig
        fields = '__all__'
        read_only_fields = ['created_time', 'updated_time', 'created_by', 'updated_by']

class GlossarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Glossary
        fields = '__all__'
        read_only_fields = ['created_time', 'updated_time', 'created_by', 'updated_by']

class TranslationTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = TranslationTask
        fields = '__all__'
        read_only_fields = ['id', 'status', 'result', 'error_message', 'created_time', 'updated_time', 'created_by', 'updated_by']

class TranslationRequestSerializer(serializers.Serializer):
    text = serializers.CharField(required=True, max_length=10000)
    source_lang = serializers.CharField(required=False, default='auto', max_length=10)
    target_lang = serializers.CharField(required=False, default='en', max_length=10)
    async_mode = serializers.BooleanField(required=False, default=False)
    model = serializers.CharField(required=False, help_text='LLMConfig name', allow_null=True)

class BatchTranslationRequestSerializer(serializers.Serializer):
    texts = serializers.ListField(child=serializers.CharField(max_length=5000), required=True, max_length=100)
    source_lang = serializers.CharField(required=False, default='auto', max_length=10)
    target_lang = serializers.CharField(required=False, default='en', max_length=10)
    model = serializers.CharField(required=False, help_text='LLMConfig name', allow_null=True)

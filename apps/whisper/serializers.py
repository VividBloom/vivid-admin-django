from rest_framework import serializers

from .models import TranscriptionTask


class TranscriptionTaskSerializer(serializers.ModelSerializer):
    """
    转写任务序列化器
    """
    class Meta:
        model = TranscriptionTask
        fields = [
            'id', 'original_filename', 'status', 'created_time', 
            'updated_time', 'language', 'duration', 'error_message',
            'detected_language', 'subtitle_cn', 'subtitle_en', 'subtitle_bilingual'
        ]
        read_only_fields = fields

class TranscriptionTaskCreateSerializer(serializers.ModelSerializer):
    """
    创建转写任务序列化器
    """
    video_file = serializers.FileField(required=True)
    language = serializers.CharField(required=False, default='auto')

    class Meta:
        model = TranscriptionTask
        fields = ['video_file', 'language']
    
    def validate_video_file(self, value):
        if value.size > 500 * 1024 * 1024:
            raise serializers.ValidationError("文件大小不能超过 500MB")
        return value

    def create(self, validated_data):
        video_file = validated_data.pop('video_file')
        original_filename = video_file.name
        language = validated_data.get('language', 'auto')
        
        # User context is handled in perform_create in ViewSet
        instance = TranscriptionTask.objects.create(
            video_file=video_file,
            original_filename=original_filename,
            language=language,
            created_by=self.context['request'].user,
            updated_by=self.context['request'].user
        )
        return instance

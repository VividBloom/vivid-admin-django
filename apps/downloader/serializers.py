from rest_framework import serializers

from .models import DownloadTask


class DownloadTaskSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = DownloadTask
        fields = ['id', 'bvid', 'title', 'url', 'file_path', 'file_size', 'status', 'status_display', 'progress', 'error_message', 'created_time', 'updated_time', 'created_by', 'created_by_username']
        read_only_fields = ['id', 'title', 'file_path', 'file_size', 'status', 'progress', 'error_message', 'created_time', 'updated_time', 'created_by']

class DownloadTaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DownloadTask
        fields = ['bvid']

    def validate_bvid(self, value):
        if not value.startswith('BV'):
            raise serializers.ValidationError("Invalid BVID format")
        return value

    def create(self, validated_data):
        # Initial status is pending
        validated_data['status'] = 'pending'
        validated_data['url'] = f"https://www.bilibili.com/video/{validated_data['bvid']}"
        return super().create(validated_data)

class BilibiliDownloadSerializer(serializers.Serializer):
    url = serializers.CharField(required=True, help_text="Bilibili视频链接")

    def validate_url(self, value):
        import re
        pattern = r'^(https?://)?(www\.bilibili\.com/video/BV[a-zA-Z0-9]+|b23\.tv/[a-zA-Z0-9]+).*$'
        if not re.match(pattern, value):
            raise serializers.ValidationError("Invalid bilibili URL")
        return value

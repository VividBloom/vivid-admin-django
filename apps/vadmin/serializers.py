from rest_framework import serializers

from .models import AdminLog, SystemSetting


class SystemSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSetting
        fields = ['id', 'key', 'value', 'description', 'is_public']

class AdminLogSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')
    content_type_name = serializers.ReadOnlyField(source='content_type.name')
    
    class Meta:
        model = AdminLog
        fields = ['id', 'action_time', 'user_email', 'content_type_name', 'object_id', 'object_repr', 'action_flag', 'change_message']

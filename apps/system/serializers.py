
from rest_framework import serializers

from .models import Config, Dict, DictItem, OperationLog


class ConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = Config
        fields = '__all__'

class DictItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = DictItem
        fields = ['id', 'label', 'value', 'sort', 'is_active']

class DictSerializer(serializers.ModelSerializer):
    items = DictItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = Dict
        fields = ['id', 'code', 'name', 'description', 'items']

class OperationLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='created_by.username', read_only=True)
    user = serializers.PrimaryKeyRelatedField(source='created_by', read_only=True)
    created_at = serializers.DateTimeField(source='created_time', read_only=True)
    
    class Meta:
        model = OperationLog
        fields = '__all__'

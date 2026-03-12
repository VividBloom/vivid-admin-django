
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.content.models import Article

from .models import Config, Dict, DictItem, OperationLog
from .serializers import (ConfigSerializer, DictItemSerializer, DictSerializer,
                          OperationLogSerializer)

User = get_user_model()

class DashboardViewSet(viewsets.ViewSet):
    """
    仪表盘数据接口
    """
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        获取统计数据
        """
        today = timezone.now().date()
        
        data = {
            'user_count': User.objects.count(),
            'article_count': Article.objects.count(),
            'log_count': OperationLog.objects.filter(created_time__date=today).count(),
            'recent_articles': Article.objects.order_by('-created_time')[:5].values('id', 'title', 'created_time'),
            'recent_logs': OperationLog.objects.order_by('-created_time')[:5].values('id', 'action', 'module', 'created_time')
        }
        return Response(data)

    @extend_schema(
        responses={200: OpenApiTypes.OBJECT},
        description="获取图表数据 (近7天操作日志数量)"
    )
    @action(detail=False, methods=['get'])
    def chart_data(self, request):
        """
        获取图表数据 (近7天操作日志数量)
        """
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=6)
        
        logs = OperationLog.objects.filter(created_time__date__range=[start_date, end_date])\
            .extra(select={'date': 'DATE(created_time)'})\
            .values('date')\
            .annotate(count=Count('id'))\
            .order_by('date')
            
        # Fill missing dates
        result = []
        log_dict = {log['date']: log['count'] for log in logs} # Note: date might be string or date obj depending on DB
        
        for i in range(7):
            date = start_date + timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            # Check if date is in log_dict keys (handling potential type mismatch if needed, usually string from extra)
            # In SQLite extra might return string, in PG date object.
            # Safe way:
            count = 0
            for k, v in log_dict.items():
                if str(k) == date_str:
                    count = v
                    break
            result.append({
                'date': date_str,
                'count': count
            })
            
        return Response(result)

class ConfigViewSet(viewsets.ModelViewSet):
    queryset = Config.objects.all().order_by('key')
    serializer_class = ConfigSerializer
    permission_classes = [permissions.IsAdminUser]

class DictViewSet(viewsets.ModelViewSet):
    queryset = Dict.objects.all().order_by('code')
    serializer_class = DictSerializer
    permission_classes = [permissions.IsAuthenticated]

class DictItemViewSet(viewsets.ModelViewSet):
    queryset = DictItem.objects.all().select_related('dict').order_by('sort')
    serializer_class = DictItemSerializer
    permission_classes = [permissions.IsAuthenticated]

class OperationLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OperationLog.objects.all().select_related('created_by')
    serializer_class = OperationLogSerializer
    permission_classes = [permissions.IsAdminUser]

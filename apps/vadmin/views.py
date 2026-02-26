from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from .models import SystemSetting, AdminLog
from .serializers import SystemSettingSerializer, AdminLogSerializer

User = get_user_model()

class SystemSettingViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows system settings to be viewed or edited.
    """
    queryset = SystemSetting.objects.all().order_by('key')
    serializer_class = SystemSettingSerializer
    permission_classes = [permissions.IsAdminUser]

class AdminLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows admin logs to be viewed.
    """
    queryset = AdminLog.objects.all().order_by('-action_time')
    serializer_class = AdminLogSerializer
    permission_classes = [permissions.IsAdminUser]

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Return dashboard statistics.
        """
        total_users = User.objects.count()
        total_logs = AdminLog.objects.count()
        recent_logs = AdminLog.objects.order_by('-action_time')[:5]
        
        serializer = self.get_serializer(recent_logs, many=True)
        
        return Response({
            'total_users': total_users,
            'total_logs': total_logs,
            'recent_activity': serializer.data
        })

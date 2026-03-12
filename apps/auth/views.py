from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Menu
from .permissions import HasModelPermission
from .serializers import (MenuSerializer, MyTokenObtainPairSerializer,
                          PermissionSerializer, RoleSerializer, UserSerializer)

User = get_user_model()

class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, HasModelPermission]

    def get_permissions(self):
        if self.action == 'me':
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        data = serializer.data
        # Add permissions
        data['permissions'] = list(request.user.get_all_permissions())
        
        # Add menus (root only, serializer handles children recursively)
        root_menus = Menu.objects.filter(parent__isnull=True, is_visible=True).order_by('sort')
        # Filter root menus by permission
        user_root_menus = []
        for menu in root_menus:
            if not menu.permission or request.user.has_perm(f"{menu.permission.content_type.app_label}.{menu.permission.codename}"):
                user_root_menus.append(menu)
                
        # Pass request context to serializer for recursive filtering
        data['menus'] = MenuSerializer(user_root_menus, many=True, context={'request': request}).data
        return Response(data)

class RoleViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all().prefetch_related('permissions')
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated, HasModelPermission]

class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [permissions.IsAuthenticated, HasModelPermission]
    filterset_fields = ['content_type']
    search_fields = ['name', 'codename']

class MenuViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.all().select_related('permission', 'parent')
    serializer_class = MenuSerializer
    permission_classes = [permissions.IsAuthenticated, HasModelPermission]

    def get_queryset(self):
        queryset = super().get_queryset().select_related('permission', 'parent')
        if self.action == 'list':
            return queryset.filter(parent__isnull=True).order_by('sort')
        return queryset

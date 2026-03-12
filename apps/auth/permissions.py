from django.contrib.auth.models import Permission
from rest_framework import permissions


class HasModelPermission(permissions.BasePermission):
    """
    检查用户是否拥有对应模型的权限（增删改查）
    通常配合 DRF 的 ViewSet 使用
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superuser always has permission
        if request.user.is_superuser:
            return True

        # Mapping HTTP method to permission codename
        perms_map = {
            'GET': ['%(app_label)s.view_%(model_name)s'],
            'OPTIONS': [],
            'HEAD': [],
            'POST': ['%(app_label)s.add_%(model_name)s'],
            'PUT': ['%(app_label)s.change_%(model_name)s'],
            'PATCH': ['%(app_label)s.change_%(model_name)s'],
            'DELETE': ['%(app_label)s.delete_%(model_name)s'],
        }

        # Check model permissions
        if hasattr(view, 'queryset') and view.queryset is not None:
            model_cls = view.queryset.model
            kwargs = {
                'app_label': model_cls._meta.app_label,
                'model_name': model_cls._meta.model_name
            }
            required_perms = [perm % kwargs for perm in perms_map.get(request.method, [])]
            return request.user.has_perms(required_perms)
            
        return False

class HasMenuPermission(permissions.BasePermission):
    """
    检查用户是否拥有该视图关联的菜单权限
    """
    def has_permission(self, request, view):
        # 假设 View 包含 permission_required 属性
        perm = getattr(view, 'permission_required', None)
        if perm:
            return request.user.has_perm(perm)
        return True

from functools import wraps

from django.core.exceptions import PermissionDenied


def require_permission(permission_codename):
    """
    视图函数权限校验装饰器
    用法:
    @require_permission('users.view_user')
    def my_view(request):
        ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
                
            if not request.user.is_authenticated:
                raise PermissionDenied("未登录")
                
            if not request.user.has_perm(permission_codename):
                raise PermissionDenied(f"缺少权限: {permission_codename}")
                
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

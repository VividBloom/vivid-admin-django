
import logging
import re

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.utils.deprecation import MiddlewareMixin

from .models import Menu

logger = logging.getLogger(__name__)

class RBACMiddleware(MiddlewareMixin):
    """
    基于URL的RBAC权限控制中间件
    根据请求路径匹配菜单配置，校验用户是否拥有对应权限
    """
    def process_request(self, request):
        if not request.user.is_authenticated:
            # 如果未登录，由后续Authentication中间件处理，这里不直接拦截，除非是必须校验的路径
            return None
        
        # 超级管理员拥有所有权限
        if request.user.is_superuser:
            return None

        current_path = request.path_info
        
        # 白名单处理 (Admin后台, 静态文件, API文档, 认证接口)
        whitelist_prefixes = [
            '/admin/', 
            '/static/', 
            '/media/', 
            '/api/auth/',
            '/api/schema/',
            '/api/docs/',
            '/api/redoc/',
        ]
        
        for prefix in whitelist_prefixes:
            if current_path.startswith(prefix):
                return None
                
        # 尝试查找匹配该路径的菜单配置
        # 注意：这里做简单的路径前缀匹配或完全匹配，视业务需求而定
        # 假设 Menu.path 存储的是前端路由或API路径
        
        # 查找是否有需要权限控制的菜单对应此路径
        # 我们查找所有有path且有permission的菜单
        # 这是一个简单的实现，实际可能需要缓存优化
        menus = Menu.objects.exclude(path__isnull=True).exclude(path='').select_related('permission')
        
        required_permission = None
        for menu in menus:
            # 这里假设 menu.path 是 API 路径的前缀或完全匹配
            # 例如 /api/system/users/
            if current_path == menu.path or (menu.path.endswith('/') and current_path.startswith(menu.path)):
                if menu.permission:
                    required_permission = f"{menu.permission.content_type.app_label}.{menu.permission.codename}"
                    break
        
        if required_permission:
            if not request.user.has_perm(required_permission):
                logger.warning(f"User {request.user.username} denied access to {current_path}. Missing permission: {required_permission}")
                raise PermissionDenied(f"您没有权限访问此资源: {required_permission}")
        
        return None


import json
import time

from django.conf import settings
from django.utils.deprecation import MiddlewareMixin

from apps.common.context import clear_current_user, set_current_user
from apps.system.models import OperationLog


class RequestUserMiddleware(MiddlewareMixin):
    """
    Request User Middleware
    Sets the current user in thread local storage for global access
    """
    def process_request(self, request):
        if hasattr(request, 'user'):
            set_current_user(request.user)

    def process_response(self, request, response):
        clear_current_user()
        return response

class OperationLogMiddleware(MiddlewareMixin):
    """
    操作日志中间件
    记录所有非GET请求的操作日志
    """

    def process_request(self, request):
        request.start_time = time.time()

    def process_response(self, request, response):
        if request.method in ['GET', 'OPTIONS', 'HEAD']:
            return response
        
        # 忽略静态文件和媒体文件
        if request.path.startswith(settings.STATIC_URL) or request.path.startswith(settings.MEDIA_URL):
            return response

        if not request.user.is_authenticated:
            return response

        try:
            user = request.user
            method = request.method
            path = request.path
            status_code = response.status_code
            
            # 计算响应时间
            start_time = getattr(request, 'start_time', time.time())
            response_time = (time.time() - start_time) * 1000

            # 获取IP
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip = x_forwarded_for.split(',')[0]
            else:
                ip = request.META.get('REMOTE_ADDR')

            # 获取User-Agent
            user_agent = request.META.get('HTTP_USER_AGENT', '')

            # 获取请求参数 (简化处理，仅记录JSON Body)
            params = {}
            if request.content_type == 'application/json':
                try:
                    if request.body:
                        params = json.loads(request.body)
                except:
                    pass
            else:
                params = request.POST.dict()

            # 敏感信息过滤
            if 'password' in params:
                params['password'] = '******'
            if 'password_confirm' in params:
                params['password_confirm'] = '******'

            # 记录日志
            OperationLog.objects.create(
                module=path.split('/')[2] if len(path.split('/')) > 2 else 'unknown',
                action=method,
                method=method,
                path=path,
                params=params,
                ip=ip,
                user_agent=user_agent,
                status_code=status_code,
                response_time=response_time
            )
        except Exception as e:
            # 避免日志记录失败影响主业务
            print(f"Operation Log Error: {e}")

        return response

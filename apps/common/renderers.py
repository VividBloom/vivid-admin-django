
import time

from rest_framework.renderers import JSONRenderer


class CustomJSONRenderer(JSONRenderer):
    """
    自定义JSON渲染器
    统一响应格式：
    {
        "code": 200,
        "message": "success",
        "data": { ... },
        "timestamp": 1234567890
    }
    """
    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = renderer_context.get('response') if renderer_context else None
        status_code = getattr(response, "status_code", 200)
        response_data = {
            'code': status_code,
            'message': 'success' if status_code < 400 else 'Request Failed',
            'msg': 'success' if status_code < 400 else 'Request Failed',
            'data': data,
            'timestamp': int(time.time())
        }
        
        # 处理异常情况 (exception handler 已经处理过了，这里不需要再包一层)
        # 如果 data 已经包含了 code/message (由 exception handler 生成)，则不再包装
        if isinstance(data, dict) and 'code' in data and ('message' in data or 'msg' in data):
            response_data = data
            
        # 处理分页情况 (data 包含 results)
        # DRF 默认分页格式: {count, next, previous, results}
        # 我们希望保持这个结构在 data 内部
        
        if response:
            if response.status_code >= 400:
                # 错误响应已经被 exception handler 处理，这里只需要确保格式一致
                # 如果 exception handler 没生效 (例如 404/500 由 Django 处理而非 DRF)，可能需要补救
                # 但通常 DRF exception handler 会捕获
                response_data['code'] = response.status_code
                if isinstance(data, dict) and 'detail' in data:
                    response_data['message'] = data['detail']
                    response_data['msg'] = data['detail']
                    response_data['data'] = None
                elif response_data.get('message') == 'success':
                    response_data['message'] = 'Request Failed'
                    response_data['msg'] = 'Request Failed'

        return super().render(response_data, accepted_media_type, renderer_context)

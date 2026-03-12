
from django.utils.translation import gettext_lazy as _
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """
    自定义异常处理
    统一返回格式：
    {
        "code": 400,
        "msg": "错误描述",
        "data": null,
        "timestamp": 1234567890
    }
    """
    response = exception_handler(exc, context)

    import time
    
    if response is not None:
        data = {
            'code': response.status_code,
            'msg': 'Request Failed',
            'data': response.data,
            'timestamp': int(time.time())
        }

        # 尝试获取详细错误信息
        if isinstance(response.data, dict):
            if 'detail' in response.data:
                data['msg'] = response.data['detail']
                del response.data['detail']
            else:
                # 取第一个错误作为msg
                for k, v in response.data.items():
                    if isinstance(v, list) and len(v) > 0:
                        data['msg'] = f"{k}: {v[0]}"
                        break
                    elif isinstance(v, str):
                        data['msg'] = v
                        break
        elif isinstance(response.data, list) and len(response.data) > 0:
             data['msg'] = response.data[0]

        response.data = data
    
    return response

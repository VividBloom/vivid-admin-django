
from django.core.exceptions import ObjectDoesNotExist, PermissionDenied, SuspiciousOperation
from django.utils.translation import gettext_lazy as _
from rest_framework import exceptions as drf_exc
from rest_framework.response import Response
from rest_framework.views import exception_handler
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError


def _status_from_exception(exc) -> int:
    if isinstance(exc, (drf_exc.NotAuthenticated, InvalidToken, TokenError)):
        return 401
    if isinstance(exc, (drf_exc.AuthenticationFailed,)):
        return 401
    if isinstance(exc, (PermissionDenied, drf_exc.PermissionDenied)):
        return 403
    if isinstance(exc, (ObjectDoesNotExist, drf_exc.NotFound)):
        return 404
    if isinstance(exc, (drf_exc.MethodNotAllowed,)):
        return 405
    if isinstance(exc, (drf_exc.Throttled,)):
        return 429
    if isinstance(exc, (drf_exc.ValidationError, SuspiciousOperation)):
        return 400
    if isinstance(exc, drf_exc.APIException):
        try:
            return int(getattr(exc, "status_code", 500))
        except Exception:
            return 500
    return 500


def _message_from_response_payload(payload) -> str:
    if isinstance(payload, dict):
        if "detail" in payload and isinstance(payload["detail"], str):
            return payload["detail"]
        # 取第一个字段的第一个错误
        for k, v in payload.items():
            if isinstance(v, list) and v:
                return f"{k}: {v[0]}"
            if isinstance(v, str):
                return v
    elif isinstance(payload, list) and payload:
        return str(payload[0])
    return "Request Failed"


def custom_exception_handler(exc, context):
    """
    全局异常处理器，返回统一结构：
    {
        "code": <http_status>,
        "message": "<错误信息>",
        "data": null,
        "timestamp": <unix_ts>
    }
    """
    response = exception_handler(exc, context)

    import time

    if response is not None:
        status_code = getattr(response, "status_code", _status_from_exception(exc))
        message = _message_from_response_payload(response.data)
        response.data = {
            "code": status_code,
            "message": message,
            "msg": message,
            "data": None,
            "timestamp": int(time.time()),
        }
        return response

    # 对未被 DRF 默认处理的异常进行兜底
    status_code = _status_from_exception(exc)
    message = str(exc) or "Request Failed"
    payload = {
        "code": status_code,
        "message": message,
        "msg": message,
        "data": None,
        "timestamp": int(time.time()),
    }
    return Response(payload, status=status_code)

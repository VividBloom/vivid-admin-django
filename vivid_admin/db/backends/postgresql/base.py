
import logging
import time

from django.db.backends.postgresql.base import \
    DatabaseWrapper as PostgresDatabaseWrapper
from django.db.backends.utils import CursorWrapper

logger = logging.getLogger('django.db.backends')

class DatabaseWrapper(PostgresDatabaseWrapper):
    """
    自定义PostgreSQL数据库包装器
    支持慢查询日志记录
    """
    def create_cursor(self, name=None):
        cursor = super().create_cursor(name)
        return CursorWrapper(cursor, self)

    def _cursor(self, name=None):
        # Override to return our custom cursor wrapper logic is usually handled by Django's CursorDebugWrapper
        # if DEBUG is True. But for production slow query logging, we might need to hook into make_debug_cursor
        # or just rely on the CursorWrapper.
        # However, Django's CursorWrapper calls connection.make_debug_cursor(cursor) if it exists.
        
        cursor = super()._cursor(name)
        return CursorWrapper(cursor, self)

    def make_debug_cursor(self, cursor):
        return SlowQueryCursorWrapper(cursor, self)

class SlowQueryCursorWrapper(CursorWrapper):
    def execute(self, sql, params=None):
        start = time.time()
        try:
            return super().execute(sql, params)
        finally:
            duration = time.time() - start
            if duration > 0.1:  # 记录超过100ms的查询
                logger.warning(
                    f"Slow query detected ({duration:.3f}s): {sql} - Params: {params}"
                )

    def executemany(self, sql, param_list):
        start = time.time()
        try:
            return super().executemany(sql, param_list)
        finally:
            duration = time.time() - start
            if duration > 0.1:
                logger.warning(
                    f"Slow query detected ({duration:.3f}s): {sql}"
                )

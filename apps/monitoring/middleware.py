import logging
import time

from django.conf import settings
from django.db import connection
from django.utils.deprecation import MiddlewareMixin

from .models import SQLLog

logger = logging.getLogger(__name__)

class SQLMonitoringMiddleware(MiddlewareMixin):
    """
    Middleware to monitor SQL query performance.
    Logs queries that exceed the configured threshold.
    Can also save all executed queries to the database.
    """
    
    def process_request(self, request):
        self.start_time = time.monotonic()

    def process_response(self, request, response):
        # Only monitor if DEBUG is on or explicitly enabled via settings
        if not settings.DEBUG and not getattr(settings, 'SQL_LOG_ENABLE', False):
            return response
            
        if not hasattr(self, 'start_time'):
            return response

        # Check connection.queries
        if not hasattr(connection, 'queries') or not connection.queries:
            return response

        threshold = getattr(settings, 'SQL_LOG_THRESHOLD', 0.5)
        save_to_db = getattr(settings, 'SQL_LOG_TO_DB', True)  # Default True as requested
        
        # Copy queries to avoid infinite loop if saving triggers more queries
        queries = list(connection.queries)
        sql_logs = []
        
        for query in queries:
            try:
                query_time = float(query.get('time', 0))
                sql = query.get('sql', '')
                is_slow = query_time > threshold
                
                # Log slow queries to console/file
                if is_slow:
                    logger.warning(
                        f"SLOW SQL ({query_time:.3f}s) > {threshold}s\n"
                        f"Path: {request.path}\n"
                        f"Method: {request.method}\n"
                        f"SQL: {sql}"
                    )
                
                # Prepare for DB save
                if save_to_db:
                    # Skip logging the log insertion itself (simple check)
                    if 'monitoring_sqllog' in sql:
                        continue
                        
                    sql_logs.append(SQLLog(
                        sql=sql,
                        duration=query_time,
                        path=request.path[:1024], # Truncate if too long
                        method=request.method,
                        is_slow=is_slow
                    ))
            except (ValueError, TypeError):
                continue
        
        # Bulk save to DB
        if sql_logs:
            try:
                SQLLog.objects.bulk_create(sql_logs)
            except Exception as e:
                logger.error(f"Failed to save SQL logs: {e}")
        
        return response

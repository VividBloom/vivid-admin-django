import logging
from typing import Any, Dict, List

from django.core.cache import cache

from config.celery import app

logger = logging.getLogger(__name__)

CACHE_TIMEOUT = 5  # Cache timeout in seconds

class CeleryMonitorService:
    """
    Service for monitoring Celery workers and queues using the Inspect API.
    """
    
    @staticmethod
    def get_workers_status() -> Dict[str, Any]:
        """
        Get real-time status of all Celery workers.
        Includes active, reserved, scheduled tasks count and worker stats.
        Results are cached for 5 seconds to prevent overloading the broker.
        """
        cache_key = 'monitoring:workers_status'
        cached_data = cache.get(cache_key)
        if cached_data:
            return cached_data

        try:
            inspector = app.control.inspect()
            if not inspector:
                return {}
                
            active = inspector.active() or {}
            reserved = inspector.reserved() or {}
            scheduled = inspector.scheduled() or {}
            stats = inspector.stats() or {}

            workers = {}
            # Collect all worker names found in any of the inspection results
            all_workers = set(active.keys()) | set(reserved.keys()) | set(scheduled.keys()) | set(stats.keys())

            for worker in all_workers:
                workers[worker] = {
                    'active_tasks': len(active.get(worker, [])),
                    'reserved_tasks': len(reserved.get(worker, [])),
                    'scheduled_tasks': len(scheduled.get(worker, [])),
                    'stats': stats.get(worker, {})
                }
            
            cache.set(cache_key, workers, timeout=CACHE_TIMEOUT)
            return workers
        except Exception as e:
            logger.error(f"Error fetching worker status: {e}")
            return {'error': str(e)}

    @staticmethod
    def get_queue_stats() -> Dict[str, Any]:
        """
        Get statistics of tasks in queues.
        Results are cached for 5 seconds.
        """
        cache_key = 'monitoring:queue_stats'
        cached_data = cache.get(cache_key)
        if cached_data:
            return cached_data

        try:
            inspector = app.control.inspect()
            if not inspector:
                return {}

            active = inspector.active() or {}
            reserved = inspector.reserved() or {}
            
            total_active = sum(len(tasks) for tasks in active.values())
            total_reserved = sum(len(tasks) for tasks in reserved.values())
            
            result = {
                'total_active': total_active,
                'total_reserved': total_reserved,
                'details': {
                    'active': active,
                    'reserved': reserved
                }
            }
            
            cache.set(cache_key, result, timeout=CACHE_TIMEOUT)
            return result
        except Exception as e:
            logger.error(f"Error fetching queue stats: {e}")
            return {'error': str(e)}

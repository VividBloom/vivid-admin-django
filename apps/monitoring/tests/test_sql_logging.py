import logging
import time
from unittest.mock import MagicMock, patch

from django.conf import settings
from django.db import connection
from django.test import TestCase, override_settings

from apps.monitoring.middleware import SQLMonitoringMiddleware
from apps.monitoring.models import SQLLog


class SQLMonitoringTests(TestCase):
    def setUp(self):
        self.middleware = SQLMonitoringMiddleware(get_response=lambda r: r)
        self.factory = MagicMock()

    @override_settings(DEBUG=True, SQL_LOG_THRESHOLD=0.1, SQL_LOG_TO_DB=True)
    @patch('apps.monitoring.middleware.logger')
    @patch('apps.monitoring.middleware.connection')
    def test_slow_query_logging_and_saving(self, mock_connection, mock_logger):
        # Simulate a request
        request = self.factory
        request.path = '/test-slow-query/'
        request.method = 'GET'
        
        # Setup mock queries
        mock_connection.queries = [
            {'sql': 'SELECT * FROM users', 'time': '0.05'},
            {'sql': 'SELECT pg_sleep(1)', 'time': '1.5'},
        ]
        
        # Process request
        self.middleware.process_request(request)
        
        # Process response
        response = MagicMock()
        self.middleware.process_response(request, response)
        
        # Verify logger was called
        self.assertTrue(mock_logger.warning.called)
        args, _ = mock_logger.warning.call_args
        self.assertIn("SLOW SQL (1.500s)", args[0])
        self.assertIn("SELECT pg_sleep(1)", args[0])
        
        # Verify DB saving
        # Since we mocked connection, the middleware thinks these are the queries.
        # But SQLLog.objects.bulk_create will try to write to the REAL test DB (which exists).
        # We need to verify that SQLLog objects were created.
        self.assertEqual(SQLLog.objects.count(), 2)
        
        slow_log = SQLLog.objects.get(duration=1.5)
        self.assertTrue(slow_log.is_slow)
        self.assertEqual(slow_log.sql, 'SELECT pg_sleep(1)')
        
        fast_log = SQLLog.objects.get(duration=0.05)
        self.assertFalse(fast_log.is_slow)

    @override_settings(DEBUG=False, SQL_LOG_ENABLE=False)
    @patch('apps.monitoring.middleware.logger')
    @patch('apps.monitoring.middleware.connection')
    def test_no_logging_in_production(self, mock_connection, mock_logger):
        request = self.factory
        
        mock_connection.queries = [
            {'sql': 'SELECT pg_sleep(1)', 'time': '1.5'},
        ]
        
        self.middleware.process_request(request)
        response = MagicMock()
        self.middleware.process_response(request, response)
        
        # Should not log
        self.assertFalse(mock_logger.warning.called)
        # Should not save
        self.assertEqual(SQLLog.objects.count(), 0)

    @override_settings(DEBUG=True, SQL_LOG_THRESHOLD=2.0, SQL_LOG_TO_DB=True)
    @patch('apps.monitoring.middleware.logger')
    @patch('apps.monitoring.middleware.connection')
    def test_threshold_respect(self, mock_connection, mock_logger):
        request = self.factory
        request.path = '/test-threshold/'
        request.method = 'GET'
        
        mock_connection.queries = [
            {'sql': 'SELECT pg_sleep(1)', 'time': '1.5'},
        ]
        
        self.middleware.process_request(request)
        response = MagicMock()
        self.middleware.process_response(request, response)
        
        self.assertFalse(mock_logger.warning.called)
        # But it SHOULD be saved if SQL_LOG_TO_DB is True
        self.assertEqual(SQLLog.objects.count(), 1)
        log = SQLLog.objects.first()
        self.assertEqual(log.duration, 1.5)
        self.assertFalse(log.is_slow)

    @override_settings(DEBUG=True, SQL_LOG_TO_DB=False)
    @patch('apps.monitoring.middleware.logger')
    @patch('apps.monitoring.middleware.connection')
    def test_saving_disabled(self, mock_connection, mock_logger):
        request = self.factory
        request.path = '/test-saving-disabled/'
        request.method = 'GET'
        mock_connection.queries = [{'sql': 'SELECT 1', 'time': '0.1'}]
        
        self.middleware.process_request(request)
        self.middleware.process_response(request, MagicMock())
        
        self.assertEqual(SQLLog.objects.count(), 0)

    @override_settings(DEBUG=False, SQL_LOG_ENABLE=True, SQL_LOG_TO_DB=True)
    @patch('apps.monitoring.middleware.logger')
    @patch('apps.monitoring.middleware.connection')
    def test_production_monitoring_enabled(self, mock_connection, mock_logger):
        request = self.factory
        request.path = '/test-prod-enabled/'
        request.method = 'GET'
        mock_connection.queries = [{'sql': 'SELECT 1', 'time': '0.1'}]
        
        self.middleware.process_request(request)
        self.middleware.process_response(request, MagicMock())
        
        self.assertEqual(SQLLog.objects.count(), 1)


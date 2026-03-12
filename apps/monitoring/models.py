from django.db import models


class SQLLog(models.Model):
    """
    Model to store executed SQL queries.
    """
    sql = models.TextField(verbose_name="SQL Statement")
    duration = models.FloatField(verbose_name="Duration (s)")
    path = models.CharField(max_length=1024, verbose_name="Request Path")
    method = models.CharField(max_length=10, verbose_name="Request Method")
    is_slow = models.BooleanField(default=False, verbose_name="Is Slow Query")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Timestamp")

    class Meta:
        verbose_name = "SQL Log"
        verbose_name_plural = "SQL Logs"
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.method} {self.path} ({self.duration:.3f}s)"

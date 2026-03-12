from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class DownloadTaskThrottle(UserRateThrottle):
    rate = '100/hour'

class BilibiliAPIThrottle(AnonRateThrottle):
    rate = '10/min'
    
    def get_cache_key(self, request, view):
        # Throttle by IP
        return self.get_ident(request)

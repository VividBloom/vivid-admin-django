from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class UnwatermarkCreateUserThrottle(UserRateThrottle):
    rate = "30/min"


class UnwatermarkCreateAnonThrottle(AnonRateThrottle):
    rate = "10/min"


class UnwatermarkStatusUserThrottle(UserRateThrottle):
    rate = "120/min"


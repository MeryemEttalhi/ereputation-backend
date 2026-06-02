from enum import Enum


class GoogleConnectionType(str, Enum):
    BUSINESS_PROFILE = "BUSINESS_PROFILE"
    # SEARCH_CONSOLE = "SEARCH_CONSOLE"  # future
    # ADS = "ADS"                        # future


class GoogleTokenStatus(str, Enum):
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"
    ERROR = "ERROR"
    DISCONNECTED = "DISCONNECTED"

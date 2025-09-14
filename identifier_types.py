from enum import Enum
from typing import Set

class IdentifierType(Enum):
    HASHED_EMAIL = "hashed_email"
    HASHED_PHONE = "hashed_phone" 
    GAID = "gaid"
    IDFA = "idfa"
    EMAIL = "email"
    PHONE = "phone"
    DEVICE_ID = "device_id"

class Platform(Enum):
    META = "meta"
    GOOGLE = "google"
    APPLE = "apple"
    TIKTOK = "tiktok"
    SNAPCHAT = "snapchat"

class PlatformConfig:
    """Maps platforms to their required identifier types"""
    
    PLATFORM_REQUIREMENTS = {
        Platform.META: {IdentifierType.HASHED_EMAIL, IdentifierType.HASHED_PHONE},
        Platform.GOOGLE: {IdentifierType.GAID, IdentifierType.HASHED_EMAIL},
        Platform.APPLE: {IdentifierType.IDFA},
        Platform.TIKTOK: {IdentifierType.EMAIL, IdentifierType.PHONE},
        Platform.SNAPCHAT: {IdentifierType.DEVICE_ID}
    }
    
    @classmethod
    def get_required_types(cls, platform: Platform) -> Set[IdentifierType]:
        return cls.PLATFORM_REQUIREMENTS.get(platform, set())
    
    @classmethod
    def is_valid_for_platform(cls, platform: Platform, identifier_type: IdentifierType) -> bool:
        return identifier_type in cls.get_required_types(platform)
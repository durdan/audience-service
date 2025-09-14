import hashlib
from typing import Dict, Any, Optional
from .identifier_types import IdentifierType, Platform, PlatformConfig

class IdentifierMapper:
    """Handles identifier transformation and validation"""
    
    def __init__(self):
        self._transformers = {
            (IdentifierType.EMAIL, IdentifierType.HASHED_EMAIL): self._hash_value,
            (IdentifierType.PHONE, IdentifierType.HASHED_PHONE): self._hash_value,
        }
    
    def map_for_platform(self, platform: Platform, identifiers: Dict[str, Any]) -> Dict[str, Any]:
        """Map identifiers to platform requirements"""
        if not isinstance(platform, Platform):
            raise ValueError(f"Invalid platform: {platform}")
        
        if not identifiers:
            raise ValueError("Identifiers cannot be empty")
        
        required_types = PlatformConfig.get_required_types(platform)
        if not required_types:
            raise ValueError(f"No requirements defined for platform: {platform}")
        
        mapped = {}
        available_types = {IdentifierType(k): v for k, v in identifiers.items() 
                          if k in [t.value for t in IdentifierType]}
        
        for required_type in required_types:
            value = self._get_or_transform_identifier(available_types, required_type)
            if value:
                mapped[required_type.value] = value
        
        if not mapped:
            raise ValueError(f"Cannot satisfy requirements for {platform.value}")
        
        return mapped
    
    def _get_or_transform_identifier(self, available: Dict[IdentifierType, Any], 
                                   target_type: IdentifierType) -> Optional[str]:
        """Get identifier directly or through transformation"""
        # Direct match
        if target_type in available:
            return str(available[target_type])
        
        # Try transformations
        for (source_type, dest_type), transformer in self._transformers.items():
            if dest_type == target_type and source_type in available:
                return transformer(available[source_type])
        
        return None
    
    def _hash_value(self, value: str) -> str:
        """Hash a value using SHA256"""
        if not value:
            raise ValueError("Cannot hash empty value")
        return hashlib.sha256(str(value).encode()).hexdigest()
import time
from typing import Dict, Any, Optional, Tuple
from .identifier_types import Platform

class IdentifierCache:
    """Simple in-memory cache with TTL"""
    
    def __init__(self, default_ttl: int = 3600):
        self.default_ttl = default_ttl
        self._cache: Dict[str, Tuple[Dict[str, Any], float]] = {}
    
    def get(self, platform: Platform, identifiers: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get cached mapping if not expired"""
        cache_key = self._generate_key(platform, identifiers)
        
        if cache_key in self._cache:
            cached_data, expiry = self._cache[cache_key]
            if time.time() < expiry:
                return cached_data
            else:
                del self._cache[cache_key]
        
        return None
    
    def set(self, platform: Platform, identifiers: Dict[str, Any], 
            mapped_data: Dict[str, Any], ttl: Optional[int] = None) -> None:
        """Cache the mapped identifiers"""
        cache_key = self._generate_key(platform, identifiers)
        expiry = time.time() + (ttl or self.default_ttl)
        self._cache[cache_key] = (mapped_data, expiry)
    
    def clear_expired(self) -> int:
        """Remove expired entries and return count removed"""
        current_time = time.time()
        expired_keys = [k for k, (_, expiry) in self._cache.items() if current_time >= expiry]
        
        for key in expired_keys:
            del self._cache[key]
        
        return len(expired_keys)
    
    def _generate_key(self, platform: Platform, identifiers: Dict[str, Any]) -> str:
        """Generate cache key from platform and identifiers"""
        sorted_items = sorted(identifiers.items())
        return f"{platform.value}:{hash(tuple(sorted_items))}"
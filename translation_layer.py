from typing import Dict, Any, List, Optional
from .identifier_types import Platform
from .identifier_mapper import IdentifierMapper
from .identifier_cache import IdentifierCache
from .optimizer import OptimizerSubagent

class TranslationLayer:
    """Main orchestrator for identifier translation with caching and optimization"""
    
    def __init__(self, cache_ttl: int = 3600):
        self.mapper = IdentifierMapper()
        self.cache = IdentifierCache(cache_ttl)
        self.optimizer = OptimizerSubagent()
    
    def translate(self, platform: Platform, identifiers: Dict[str, Any], 
                 use_cache: bool = True) -> Dict[str, Any]:
        """Translate identifiers for a specific platform"""
        if not isinstance(platform, Platform):
            raise ValueError(f"Invalid platform: {platform}")
        
        # Try cache first
        if use_cache:
            cached_result = self.cache.get(platform, identifiers)
            if cached_result:
                return cached_result
        
        # Perform mapping
        mapped_identifiers = self.mapper.map_for_platform(platform, identifiers)
        
        # Cache the result
        if use_cache:
            self.cache.set(platform, identifiers, mapped_identifiers)
        
        return mapped_identifiers
    
    def translate_batch(self, requests: List[Dict]) -> List[Dict]:
        """Translate multiple requests with optimization"""
        if not requests:
            return []
        
        # Validate request format
        for req in requests:
            if 'platform' not in req or 'identifiers' not in req:
                raise ValueError("Each request must have 'platform' and 'identifiers'")
        
        # Optimize batch processing
        optimized_requests = self.optimizer.optimize_batch_mapping(requests)
        
        results = []
        for req in optimized_requests:
            try:
                platform = Platform(req['platform'])
                identifiers = req['identifiers']
                mapped = self.translate(platform, identifiers)
                results.append({
                    'success': True,
                    'platform': req['platform'],
                    'mapped_identifiers': mapped
                })
            except Exception as e:
                results.append({
                    'success': False,
                    'platform': req.get('platform'),
                    'error': str(e)
                })
        
        return results
    
    def warm_cache(self, platform: Platform, common_identifiers: List[Dict[str, Any]]) -> int:
        """Pre-warm cache with common identifier patterns"""
        suggestions = self.optimizer.suggest_cache_warming(platform, common_identifiers)
        
        warmed_count = 0
        for identifiers in suggestions:
            try:
                self.translate(platform, identifiers, use_cache=True)
                warmed_count += 1
            except Exception:
                continue  # Skip invalid identifiers
        
        return warmed_count
    
    def cleanup_cache(self) -> int:
        """Remove expired cache entries"""
        return self.cache.clear_expired()
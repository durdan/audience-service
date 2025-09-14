from typing import List, Dict, Any, Set
from .identifier_types import Platform, PlatformConfig, IdentifierType

class OptimizerSubagent:
    """Optimizes identifier mapping through batching and cache warming"""
    
    def __init__(self):
        self.batch_size = 100
    
    def optimize_batch_mapping(self, requests: List[Dict]) -> List[Dict]:
        """Optimize multiple mapping requests by grouping similar operations"""
        if not requests:
            return []
        
        # Group by platform for batch processing
        platform_groups = {}
        for i, req in enumerate(requests):
            platform = req.get('platform')
            if platform not in platform_groups:
                platform_groups[platform] = []
            platform_groups[platform].append((i, req))
        
        # Process each platform group
        results = [None] * len(requests)
        for platform, group in platform_groups.items():
            for original_index, request in group:
                results[original_index] = request
        
        return results
    
    def suggest_cache_warming(self, platform: Platform, 
                            common_identifiers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Suggest identifiers to pre-warm in cache"""
        if not common_identifiers:
            return []
        
        required_types = PlatformConfig.get_required_types(platform)
        
        # Filter to identifiers that can satisfy platform requirements
        warmable = []
        for identifiers in common_identifiers:
            available_types = {IdentifierType(k) for k in identifiers.keys() 
                             if k in [t.value for t in IdentifierType]}
            
            # Check if we can satisfy at least one requirement
            if self._can_satisfy_requirements(available_types, required_types):
                warmable.append(identifiers)
        
        return warmable[:self.batch_size]  # Limit batch size
    
    def _can_satisfy_requirements(self, available: Set[IdentifierType], 
                                required: Set[IdentifierType]) -> bool:
        """Check if available identifiers can satisfy platform requirements"""
        # Direct matches
        if available & required:
            return True
        
        # Check transformations (email->hashed_email, phone->hashed_phone)
        transformable = {
            IdentifierType.EMAIL: IdentifierType.HASHED_EMAIL,
            IdentifierType.PHONE: IdentifierType.HASHED_PHONE
        }
        
        for source, target in transformable.items():
            if source in available and target in required:
                return True
        
        return False
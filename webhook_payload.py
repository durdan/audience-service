from dataclasses import dataclass
from typing import Dict, Any, Optional
from datetime import datetime

@dataclass
class WebhookPayload:
    audience_type: str
    action: str
    identifiers: Dict[str, Any]
    surface: str
    campaign_id: str
    journey_id: str
    timestamp: str
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WebhookPayload':
        """Create WebhookPayload from dictionary with required field extraction."""
        required_fields = [
            'audience_type', 'action', 'identifiers', 
            'surface', 'campaign_id', 'journey_id', 'timestamp'
        ]
        
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        
        return cls(
            audience_type=data['audience_type'],
            action=data['action'],
            identifiers=data['identifiers'],
            surface=data['surface'],
            campaign_id=data['campaign_id'],
            journey_id=data['journey_id'],
            timestamp=data['timestamp']
        )
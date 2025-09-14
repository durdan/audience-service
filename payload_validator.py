from datetime import datetime
from typing import Dict, Any
from validation_error import ValidationError

class PayloadValidator:
    """Validates webhook payload fields according to Xtremepush Journey Builder 2.0 specs."""
    
    VALID_AUDIENCE_TYPES = {"user", "device", "custom"}
    VALID_ACTIONS = {"enter", "exit", "update", "trigger"}
    
    @staticmethod
    def validate_audience_type(audience_type: str) -> None:
        """Validate audience_type field."""
        if not isinstance(audience_type, str):
            raise ValidationError("audience_type", "Must be a string")
        
        if audience_type not in PayloadValidator.VALID_AUDIENCE_TYPES:
            raise ValidationError(
                "audience_type", 
                f"Must be one of: {', '.join(PayloadValidator.VALID_AUDIENCE_TYPES)}"
            )
    
    @staticmethod
    def validate_action(action: str) -> None:
        """Validate action field."""
        if not isinstance(action, str):
            raise ValidationError("action", "Must be a string")
        
        if action not in PayloadValidator.VALID_ACTIONS:
            raise ValidationError(
                "action",
                f"Must be one of: {', '.join(PayloadValidator.VALID_ACTIONS)}"
            )
    
    @staticmethod
    def validate_identifiers(identifiers: Dict[str, Any]) -> None:
        """Validate identifiers field."""
        if not isinstance(identifiers, dict):
            raise ValidationError("identifiers", "Must be a dictionary")
        
        if not identifiers:
            raise ValidationError("identifiers", "Must contain at least one identifier")
        
        for key, value in identifiers.items():
            if not isinstance(key, str) or not key.strip():
                raise ValidationError("identifiers", "All keys must be non-empty strings")
            if value is None or (isinstance(value, str) and not value.strip()):
                raise ValidationError("identifiers", f"Value for '{key}' cannot be empty")
    
    @staticmethod
    def validate_surface(surface: str) -> None:
        """Validate surface field."""
        if not isinstance(surface, str):
            raise ValidationError("surface", "Must be a string")
        
        if not surface.strip():
            raise ValidationError("surface", "Cannot be empty")
    
    @staticmethod
    def validate_campaign_id(campaign_id: str) -> None:
        """Validate campaign_id field."""
        if not isinstance(campaign_id, str):
            raise ValidationError("campaign_id", "Must be a string")
        
        if not campaign_id.strip():
            raise ValidationError("campaign_id", "Cannot be empty")
    
    @staticmethod
    def validate_journey_id(journey_id: str) -> None:
        """Validate journey_id field."""
        if not isinstance(journey_id, str):
            raise ValidationError("journey_id", "Must be a string")
        
        if not journey_id.strip():
            raise ValidationError("journey_id", "Cannot be empty")
    
    @staticmethod
    def validate_timestamp(timestamp: str) -> None:
        """Validate timestamp field (ISO 8601 format)."""
        if not isinstance(timestamp, str):
            raise ValidationError("timestamp", "Must be a string")
        
        try:
            datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except ValueError:
            raise ValidationError("timestamp", "Must be a valid ISO 8601 timestamp")
    
    @classmethod
    def validate_payload(cls, payload: 'WebhookPayload') -> None:
        """Validate all fields in the webhook payload."""
        cls.validate_audience_type(payload.audience_type)
        cls.validate_action(payload.action)
        cls.validate_identifiers(payload.identifiers)
        cls.validate_surface(payload.surface)
        cls.validate_campaign_id(payload.campaign_id)
        cls.validate_journey_id(payload.journey_id)
        cls.validate_timestamp(payload.timestamp)
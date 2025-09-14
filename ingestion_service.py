from typing import Dict, Any
from webhook_payload import WebhookPayload
from payload_validator import PayloadValidator
from validation_error import ValidationError

class IngestionService:
    """Service to handle webhook payload ingestion with validation."""
    
    def __init__(self):
        self.validator = PayloadValidator()
    
    def process_webhook(self, raw_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process incoming webhook payload with validation.
        
        Returns success response or raises ValidationError.
        """
        try:
            # Parse payload
            payload = WebhookPayload.from_dict(raw_payload)
            
            # Validate payload
            self.validator.validate_payload(payload)
            
            # Process the validated payload (placeholder for actual business logic)
            result = self._handle_validated_payload(payload)
            
            return {
                "status": "success",
                "message": "Webhook processed successfully",
                "payload_id": result["id"]
            }
            
        except ValueError as e:
            raise ValidationError("payload", str(e))
    
    def _handle_validated_payload(self, payload: WebhookPayload) -> Dict[str, Any]:
        """
        Handle the validated payload - placeholder for actual processing logic.
        In real implementation, this would save to database, trigger events, etc.
        """
        # Simulate processing
        return {
            "id": f"{payload.journey_id}_{payload.campaign_id}_{hash(payload.timestamp)}",
            "processed_at": payload.timestamp
        }
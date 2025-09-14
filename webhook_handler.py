import json
from typing import Dict, Any
from ingestion_service import IngestionService
from validation_error import ValidationError

class WebhookHandler:
    """HTTP handler for webhook endpoints."""
    
    def __init__(self):
        self.ingestion_service = IngestionService()
    
    def handle_webhook(self, request_body: str) -> Dict[str, Any]:
        """
        Handle incoming webhook HTTP request.
        
        Returns HTTP response dict with status code and body.
        """
        try:
            # Parse JSON payload
            try:
                payload = json.loads(request_body)
            except json.JSONDecodeError:
                return {
                    "status_code": 400,
                    "body": {"error": "Invalid JSON payload"}
                }
            
            # Process webhook
            result = self.ingestion_service.process_webhook(payload)
            
            return {
                "status_code": 200,
                "body": result
            }
            
        except ValidationError as e:
            return {
                "status_code": 400,
                "body": {
                    "error": "Validation failed",
                    "field": e.field,
                    "message": e.message
                }
            }
        except Exception as e:
            return {
                "status_code": 500,
                "body": {"error": "Internal server error"}
            }
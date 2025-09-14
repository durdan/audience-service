import unittest
from ingestion_service import IngestionService
from validation_error import ValidationError

class TestIngestionService(unittest.TestCase):
    
    def setUp(self):
        self.service = IngestionService()
    
    def test_valid_webhook_processing(self):
        """Test processing of valid webhook payload."""
        valid_payload = {
            "audience_type": "user",
            "action": "enter",
            "identifiers": {"user_id": "123"},
            "surface": "email",
            "campaign_id": "camp_123",
            "journey_id": "journey_456",
            "timestamp": "2023-12-01T10:30:00Z"
        }
        
        result = self.service.process_webhook(valid_payload)
        
        self.assertEqual(result["status"], "success")
        self.assertIn("payload_id", result)
    
    def test_missing_required_field(self):
        """Test webhook processing with missing required field."""
        invalid_payload = {
            "audience_type": "user",
            "action": "enter",
            # Missing identifiers
            "surface": "email",
            "campaign_id": "camp_123",
            "journey_id": "journey_456",
            "timestamp": "2023-12-01T10:30:00Z"
        }
        
        with self.assertRaises(ValidationError):
            self.service.process_webhook(invalid_payload)
    
    def test_invalid_field_value(self):
        """Test webhook processing with invalid field value."""
        invalid_payload = {
            "audience_type": "invalid_type",  # Invalid value
            "action": "enter",
            "identifiers": {"user_id": "123"},
            "surface": "email",
            "campaign_id": "camp_123",
            "journey_id": "journey_456",
            "timestamp": "2023-12-01T10:30:00Z"
        }
        
        with self.assertRaises(ValidationError) as cm:
            self.service.process_webhook(invalid_payload)
        self.assertEqual(cm.exception.field, "audience_type")

if __name__ == '__main__':
    unittest.main()
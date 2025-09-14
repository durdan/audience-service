import unittest
from payload_validator import PayloadValidator
from validation_error import ValidationError
from webhook_payload import WebhookPayload

class TestPayloadValidator(unittest.TestCase):
    
    def test_valid_audience_type(self):
        """Test valid audience types pass validation."""
        for audience_type in ["user", "device", "custom"]:
            PayloadValidator.validate_audience_type(audience_type)  # Should not raise
    
    def test_invalid_audience_type(self):
        """Test invalid audience types raise ValidationError."""
        with self.assertRaises(ValidationError) as cm:
            PayloadValidator.validate_audience_type("invalid")
        self.assertEqual(cm.exception.field, "audience_type")
    
    def test_valid_action(self):
        """Test valid actions pass validation."""
        for action in ["enter", "exit", "update", "trigger"]:
            PayloadValidator.validate_action(action)  # Should not raise
    
    def test_invalid_action(self):
        """Test invalid actions raise ValidationError."""
        with self.assertRaises(ValidationError) as cm:
            PayloadValidator.validate_action("invalid")
        self.assertEqual(cm.exception.field, "action")
    
    def test_valid_identifiers(self):
        """Test valid identifiers pass validation."""
        valid_identifiers = {"user_id": "123", "email": "test@example.com"}
        PayloadValidator.validate_identifiers(valid_identifiers)  # Should not raise
    
    def test_empty_identifiers(self):
        """Test empty identifiers raise ValidationError."""
        with self.assertRaises(ValidationError) as cm:
            PayloadValidator.validate_identifiers({})
        self.assertEqual(cm.exception.field, "identifiers")
    
    def test_invalid_identifier_values(self):
        """Test identifiers with empty values raise ValidationError."""
        with self.assertRaises(ValidationError):
            PayloadValidator.validate_identifiers({"user_id": ""})
    
    def test_valid_timestamp(self):
        """Test valid ISO 8601 timestamps pass validation."""
        valid_timestamps = [
            "2023-12-01T10:30:00Z",
            "2023-12-01T10:30:00+00:00",
            "2023-12-01T10:30:00.123Z"
        ]
        for timestamp in valid_timestamps:
            PayloadValidator.validate_timestamp(timestamp)  # Should not raise
    
    def test_invalid_timestamp(self):
        """Test invalid timestamps raise ValidationError."""
        with self.assertRaises(ValidationError) as cm:
            PayloadValidator.validate_timestamp("invalid-timestamp")
        self.assertEqual(cm.exception.field, "timestamp")
    
    def test_complete_payload_validation(self):
        """Test validation of complete valid payload."""
        payload = WebhookPayload(
            audience_type="user",
            action="enter",
            identifiers={"user_id": "123"},
            surface="email",
            campaign_id="camp_123",
            journey_id="journey_456",
            timestamp="2023-12-01T10:30:00Z"
        )
        PayloadValidator.validate_payload(payload)  # Should not raise

if __name__ == '__main__':
    unittest.main()
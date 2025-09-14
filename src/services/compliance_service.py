from typing import Dict, Any, List
from datetime import datetime
from ..models.data_models import ComplianceResult, DataRecord

class ComplianceError(Exception):
    pass

class ComplianceService:
    def __init__(self):
        self.rules = {
            "required_fields": ["id", "timestamp"],
            "max_data_size": 1000000,  # 1MB
            "forbidden_fields": ["password", "ssn", "credit_card"]
        }
    
    def check_compliance(self, record: DataRecord) -> ComplianceResult:
        violations = []
        
        # Check required fields
        for field in self.rules["required_fields"]:
            if not hasattr(record, field) or getattr(record, field) is None:
                violations.append(f"Missing required field: {field}")
        
        # Check data size
        data_size = len(str(record.data))
        if data_size > self.rules["max_data_size"]:
            violations.append(f"Data size {data_size} exceeds limit {self.rules['max_data_size']}")
        
        # Check for forbidden fields
        for field in self.rules["forbidden_fields"]:
            if self._contains_forbidden_field(record.data, field):
                violations.append(f"Contains forbidden field: {field}")
        
        return ComplianceResult(
            record_id=record.id,
            is_compliant=len(violations) == 0,
            violations=violations,
            checked_at=datetime.now()
        )
    
    def _contains_forbidden_field(self, data: Dict[str, Any], field: str) -> bool:
        if field in data:
            return True
        
        for value in data.values():
            if isinstance(value, dict):
                if self._contains_forbidden_field(value, field):
                    return True
        
        return False
    
    def batch_check(self, records: List[DataRecord]) -> List[ComplianceResult]:
        if not records:
            raise ComplianceError("No records provided for compliance check")
        
        return [self.check_compliance(record) for record in records]
    
    def update_rules(self, new_rules: Dict[str, Any]):
        if not isinstance(new_rules, dict):
            raise ComplianceError("Rules must be a dictionary")
        
        self.rules.update(new_rules)
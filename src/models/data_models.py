from dataclasses import dataclass
from typing import Dict, Any, Optional, List
from datetime import datetime
import json

@dataclass
class DataRecord:
    id: str
    source: str
    data: Dict[str, Any]
    timestamp: datetime
    format: str = "json"
    
    def validate(self) -> bool:
        return bool(self.id and self.source and self.data)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "source": self.source,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "format": self.format
        }

@dataclass
class ComplianceResult:
    record_id: str
    is_compliant: bool
    violations: List[str]
    checked_at: datetime
    
@dataclass
class TranslationResult:
    original_format: str
    target_format: str
    data: Dict[str, Any]
    success: bool
    error_message: Optional[str] = None
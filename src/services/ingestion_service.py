from typing import Dict, Any, List
from datetime import datetime
import uuid
from ..models.data_models import DataRecord

class IngestionError(Exception):
    pass

class IngestionService:
    def __init__(self):
        self.processed_records = []
    
    def ingest_data(self, source: str, data: Dict[str, Any], format: str = "json") -> DataRecord:
        if not source:
            raise IngestionError("Source cannot be empty")
        
        if not data:
            raise IngestionError("Data cannot be empty")
        
        if not isinstance(data, dict):
            raise IngestionError("Data must be a dictionary")
        
        record = DataRecord(
            id=str(uuid.uuid4()),
            source=source,
            data=data,
            timestamp=datetime.now(),
            format=format
        )
        
        if not record.validate():
            raise IngestionError("Invalid record created")
        
        self.processed_records.append(record)
        return record
    
    def batch_ingest(self, records: List[Dict[str, Any]]) -> List[DataRecord]:
        if not records:
            raise IngestionError("No records provided for batch ingestion")
        
        results = []
        for record_data in records:
            try:
                record = self.ingest_data(
                    source=record_data.get("source", ""),
                    data=record_data.get("data", {}),
                    format=record_data.get("format", "json")
                )
                results.append(record)
            except IngestionError as e:
                # Log error but continue processing other records
                continue
        
        return results
    
    def get_processed_count(self) -> int:
        return len(self.processed_records)
from typing import Dict, Any, List, Optional
import sqlite3
import json
from datetime import datetime

class DatabaseError(Exception):
    pass

class DatabaseConnector:
    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.connection = None
        self._initialize_db()
    
    def _initialize_db(self):
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS records (
                    id TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    data TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    format TEXT DEFAULT 'json'
                )
            """)
            self.connection.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to initialize database: {e}")
    
    def save_record(self, record_data: Dict[str, Any]) -> bool:
        if not self.connection:
            raise DatabaseError("Database connection not established")
        
        try:
            self.connection.execute("""
                INSERT INTO records (id, source, data, timestamp, format)
                VALUES (?, ?, ?, ?, ?)
            """, (
                record_data["id"],
                record_data["source"],
                json.dumps(record_data["data"]),
                record_data["timestamp"],
                record_data.get("format", "json")
            ))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save record: {e}")
    
    def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        if not self.connection:
            raise DatabaseError("Database connection not established")
        
        try:
            cursor = self.connection.execute(
                "SELECT id, source, data, timestamp, format FROM records WHERE id = ?",
                (record_id,)
            )
            row = cursor.fetchone()
            
            if row:
                return {
                    "id": row[0],
                    "source": row[1],
                    "data": json.loads(row[2]),
                    "timestamp": row[3],
                    "format": row[4]
                }
            return None
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get record: {e}")
    
    def get_all_records(self) -> List[Dict[str, Any]]:
        if not self.connection:
            raise DatabaseError("Database connection not established")
        
        try:
            cursor = self.connection.execute(
                "SELECT id, source, data, timestamp, format FROM records"
            )
            rows = cursor.fetchall()
            
            return [{
                "id": row[0],
                "source": row[1],
                "data": json.loads(row[2]),
                "timestamp": row[3],
                "format": row[4]
            } for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get records: {e}")
    
    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None
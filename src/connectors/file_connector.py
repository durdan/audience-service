import json
import os
from typing import Dict, Any, List
from pathlib import Path

class FileConnectorError(Exception):
    pass

class FileConnector:
    def __init__(self, base_path: str = "./data"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(exist_ok=True)
    
    def save_to_file(self, filename: str, data: Dict[str, Any]) -> bool:
        if not filename:
            raise FileConnectorError("Filename cannot be empty")
        
        file_path = self.base_path / filename
        
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            return True
        except (IOError, TypeError) as e:
            raise FileConnectorError(f"Failed to save file {filename}: {e}")
    
    def load_from_file(self, filename: str) -> Dict[str, Any]:
        if not filename:
            raise FileConnectorError("Filename cannot be empty")
        
        file_path = self.base_path / filename
        
        if not file_path.exists():
            raise FileConnectorError(f"File {filename} does not exist")
        
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except (IOError, json.JSONDecodeError) as e:
            raise FileConnectorError(f"Failed to load file {filename}: {e}")
    
    def list_files(self) -> List[str]:
        try:
            return [f.name for f in self.base_path.iterdir() if f.is_file()]
        except OSError as e:
            raise FileConnectorError(f"Failed to list files: {e}")
    
    def delete_file(self, filename: str) -> bool:
        if not filename:
            raise FileConnectorError("Filename cannot be empty")
        
        file_path = self.base_path / filename
        
        try:
            if file_path.exists():
                file_path.unlink()
                return True
            return False
        except OSError as e:
            raise FileConnectorError(f"Failed to delete file {filename}: {e}")
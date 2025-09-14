import hashlib
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum

class ActionType(Enum):
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    GDPR_REQUEST = "gdpr_request"
    GDPR_COMPLETED = "gdpr_completed"
    DATA_SYNC = "data_sync"

@dataclass
class AuditEntry:
    timestamp: str
    action: str
    platform: str
    user_hash: str
    details: Dict[str, Any]
    request_id: str

@dataclass
class HashedUserData:
    user_hash: str
    email_hash: str
    phone_hash: Optional[str]
    metadata: Dict[str, Any]
    created_at: str
    updated_at: str

class HashingService:
    @staticmethod
    def hash_identifier(identifier: str) -> str:
        """Hash any identifier using SHA-256"""
        if not identifier or not isinstance(identifier, str):
            raise ValueError("Identifier must be a non-empty string")
        
        return hashlib.sha256(identifier.encode('utf-8')).hexdigest()
    
    @staticmethod
    def hash_user_data(email: str, phone: str = None) -> Dict[str, str]:
        """Hash user identifiers, returning hash mapping"""
        if not email:
            raise ValueError("Email is required")
        
        hashes = {
            'email_hash': HashingService.hash_identifier(email),
            'user_hash': HashingService.hash_identifier(email)  # Primary identifier
        }
        
        if phone:
            hashes['phone_hash'] = HashingService.hash_identifier(phone)
        
        return hashes

class AuditLogger:
    def __init__(self):
        self.audit_log: List[AuditEntry] = []
    
    def log_event(self, action: ActionType, platform: str, user_hash: str, 
                  details: Dict[str, Any], request_id: str = None) -> None:
        """Log audit event with timestamp and details"""
        if not platform:
            raise ValueError("Platform is required")
        if not user_hash:
            raise ValueError("User hash is required")
        
        entry = AuditEntry(
            timestamp=datetime.utcnow().isoformat(),
            action=action.value,
            platform=platform,
            user_hash=user_hash,
            details=details or {},
            request_id=request_id or f"req_{datetime.utcnow().timestamp()}"
        )
        
        self.audit_log.append(entry)
    
    def get_user_audit_trail(self, user_hash: str) -> List[AuditEntry]:
        """Get all audit entries for a specific user"""
        return [entry for entry in self.audit_log if entry.user_hash == user_hash]
    
    def get_audit_log(self, limit: int = 100) -> List[AuditEntry]:
        """Get recent audit entries"""
        return self.audit_log[-limit:]

class DataStore:
    def __init__(self):
        self.users: Dict[str, HashedUserData] = {}
        self.deleted_users: Dict[str, str] = {}  # hash -> deletion_timestamp
    
    def store_user(self, user_data: HashedUserData) -> None:
        self.users[user_data.user_hash] = user_data
    
    def get_user(self, user_hash: str) -> Optional[HashedUserData]:
        return self.users.get(user_hash)
    
    def delete_user(self, user_hash: str) -> bool:
        if user_hash in self.users:
            del self.users[user_hash]
            self.deleted_users[user_hash] = datetime.utcnow().isoformat()
            return True
        return False
    
    def is_user_deleted(self, user_hash: str) -> bool:
        return user_hash in self.deleted_users

class GDPRService:
    def __init__(self, data_store: DataStore, audit_logger: AuditLogger):
        self.data_store = data_store
        self.audit_logger = audit_logger
    
    def process_forget_me_request(self, email: str, platform: str, 
                                request_id: str = None) -> Dict[str, Any]:
        """Process GDPR forget-me request"""
        if not email:
            raise ValueError("Email is required for GDPR request")
        
        user_hash = HashingService.hash_identifier(email)
        
        # Log the request
        self.audit_logger.log_event(
            ActionType.GDPR_REQUEST,
            platform,
            user_hash,
            {"email_provided": True, "request_type": "forget_me"},
            request_id
        )
        
        # Check if user exists
        user_data = self.data_store.get_user(user_hash)
        if not user_data:
            return {
                "status": "not_found",
                "message": "No data found for provided identifier",
                "user_hash": user_hash
            }
        
        # Delete user data
        deleted = self.data_store.delete_user(user_hash)
        
        if deleted:
            # Log completion
            self.audit_logger.log_event(
                ActionType.GDPR_COMPLETED,
                platform,
                user_hash,
                {"data_deleted": True, "deletion_method": "forget_me"},
                request_id
            )
            
            return {
                "status": "completed",
                "message": "All user data has been deleted",
                "user_hash": user_hash,
                "deleted_at": datetime.utcnow().isoformat()
            }
        
        return {
            "status": "error",
            "message": "Failed to delete user data",
            "user_hash": user_hash
        }

class ComplianceService:
    def __init__(self):
        self.data_store = DataStore()
        self.audit_logger = AuditLogger()
        self.gdpr_service = GDPRService(self.data_store, self.audit_logger)
    
    def create_user(self, email: str, phone: str = None, metadata: Dict[str, Any] = None,
                   platform: str = "default") -> Dict[str, str]:
        """Create user with hashed identifiers"""
        if not email:
            raise ValueError("Email is required")
        
        # Hash identifiers
        hashes = HashingService.hash_user_data(email, phone)
        
        # Create user data (no raw PII stored)
        user_data = HashedUserData(
            user_hash=hashes['user_hash'],
            email_hash=hashes['email_hash'],
            phone_hash=hashes.get('phone_hash'),
            metadata=metadata or {},
            created_at=datetime.utcnow().isoformat(),
            updated_at=datetime.utcnow().isoformat()
        )
        
        # Store user
        self.data_store.store_user(user_data)
        
        # Log event
        self.audit_logger.log_event(
            ActionType.USER_CREATED,
            platform,
            user_data.user_hash,
            {
                "has_phone": phone is not None,
                "metadata_keys": list(metadata.keys()) if metadata else []
            }
        )
        
        return {
            "user_hash": user_data.user_hash,
            "email_hash": user_data.email_hash,
            "phone_hash": user_data.phone_hash
        }
    
    def sync_user_data(self, email: str, updates: Dict[str, Any], 
                      platform: str) -> Dict[str, Any]:
        """Sync user data across platforms"""
        if not email or not platform:
            raise ValueError("Email and platform are required")
        
        user_hash = HashingService.hash_identifier(email)
        
        # Check if user is deleted
        if self.data_store.is_user_deleted(user_hash):
            raise ValueError("Cannot sync data for deleted user")
        
        user_data = self.data_store.get_user(user_hash)
        if not user_data:
            raise ValueError("User not found")
        
        # Update metadata only (no PII)
        if 'metadata' in updates:
            user_data.metadata.update(updates['metadata'])
            user_data.updated_at = datetime.utcnow().isoformat()
            self.data_store.store_user(user_data)
        
        # Log sync event
        self.audit_logger.log_event(
            ActionType.DATA_SYNC,
            platform,
            user_hash,
            {
                "sync_type": "metadata_update",
                "updated_fields": list(updates.keys())
            }
        )
        
        return {"status": "synced", "user_hash": user_hash}
    
    def process_gdpr_request(self, email: str, platform: str) -> Dict[str, Any]:
        """Process GDPR forget-me request"""
        return self.gdpr_service.process_forget_me_request(email, platform)
    
    def get_audit_trail(self, email: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get audit trail for user or general audit log"""
        if email:
            user_hash = HashingService.hash_identifier(email)
            entries = self.audit_logger.get_user_audit_trail(user_hash)
        else:
            entries = self.audit_logger.get_audit_log(limit)
        
        return [asdict(entry) for entry in entries]
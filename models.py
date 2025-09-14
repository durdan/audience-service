from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from enum import Enum

class Platform(str, Enum):
    FACEBOOK = "facebook"
    GOOGLE = "google"
    TWITTER = "twitter"
    LINKEDIN = "linkedin"

class AudienceSyncRequest(BaseModel):
    user_ids: List[str]
    source_platform: Platform
    target_platforms: List[Platform]
    sync_type: str = "full"  # full, incremental, or delta
    metadata: Optional[Dict[str, Any]] = None

    @validator('user_ids')
    def validate_user_ids(cls, v):
        if not v:
            raise ValueError("user_ids cannot be empty")
        if len(v) > 10000:
            raise ValueError("user_ids cannot exceed 10,000 entries")
        return v

    @validator('target_platforms')
    def validate_target_platforms(cls, v, values):
        if not v:
            raise ValueError("target_platforms cannot be empty")
        if 'source_platform' in values and values['source_platform'] in v:
            raise ValueError("source_platform cannot be in target_platforms")
        return v

    @validator('sync_type')
    def validate_sync_type(cls, v):
        if v not in ['full', 'incremental', 'delta']:
            raise ValueError("sync_type must be 'full', 'incremental', or 'delta'")
        return v

class ForgetRequest(BaseModel):
    user_ids: List[str]
    platforms: List[Platform]
    retention_days: Optional[int] = 0  # 0 means immediate deletion
    anonymize_only: bool = False

    @validator('user_ids')
    def validate_user_ids(cls, v):
        if not v:
            raise ValueError("user_ids cannot be empty")
        if len(v) > 5000:
            raise ValueError("user_ids cannot exceed 5,000 entries for forget requests")
        return v

    @validator('platforms')
    def validate_platforms(cls, v):
        if not v:
            raise ValueError("platforms cannot be empty")
        return v

    @validator('retention_days')
    def validate_retention_days(cls, v):
        if v < 0:
            raise ValueError("retention_days cannot be negative")
        return v

class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str

class ErrorResponse(BaseModel):
    error: str
    message: str
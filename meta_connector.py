import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from urllib.parse import urljoin
import requests


class MetaAPIError(Exception):
    """Custom exception for Meta API errors"""
    def __init__(self, message: str, code: Optional[str] = None, status_code: Optional[int] = None):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(f"Meta API Error: {message}")


@dataclass
class MetaMember:
    """Represents an audience member"""
    email: Optional[str] = None
    phone: Optional[str] = None
    
    def __post_init__(self):
        if not self.email and not self.phone:
            raise ValueError("Member must have either email or phone")


@dataclass
class MetaAudience:
    """Represents a Meta custom audience"""
    id: Optional[str] = None
    name: str = ""
    description: str = ""
    subtype: str = "CUSTOM"
    customer_file_source: str = "USER_PROVIDED_ONLY"
    is_archived: bool = False
    approximate_count: int = 0


class RateLimiter:
    """Simple rate limiter for API calls"""
    def __init__(self, max_calls: int = 200, window_seconds: int = 3600):
        self.max_calls = max_calls
        self.window_seconds = window_seconds
        self.calls = []
    
    def wait_if_needed(self):
        """Wait if rate limit would be exceeded"""
        now = time.time()
        # Remove old calls outside the window
        self.calls = [call_time for call_time in self.calls if now - call_time < self.window_seconds]
        
        if len(self.calls) >= self.max_calls:
            sleep_time = self.window_seconds - (now - self.calls[0]) + 1
            if sleep_time > 0:
                time.sleep(sleep_time)
                self.calls = []
        
        self.calls.append(now)


class MetaConnector:
    """Meta Marketing API connector for audience management"""
    
    BASE_URL = "https://graph.facebook.com/v18.0/"
    
    def __init__(self, access_token: str, ad_account_id: str):
        if not access_token or not ad_account_id:
            raise ValueError("access_token and ad_account_id are required")
        
        self.access_token = access_token
        self.ad_account_id = ad_account_id.replace('act_', '')  # Remove prefix if present
        self.rate_limiter = RateLimiter()
        self.session = requests.Session()
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make HTTP request with rate limiting and error handling"""
        self.rate_limiter.wait_if_needed()
        
        url = urljoin(self.BASE_URL, endpoint)
        request_params = {"access_token": self.access_token}
        if params:
            request_params.update(params)
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=request_params, timeout=30)
            elif method.upper() == "POST":
                response = self.session.post(url, params=request_params, json=data, timeout=30)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, params=request_params, timeout=30)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    error_msg = error_data.get('error', {}).get('message', str(e))
                    error_code = error_data.get('error', {}).get('code')
                    raise MetaAPIError(error_msg, error_code, e.response.status_code)
                except json.JSONDecodeError:
                    pass
            raise MetaAPIError(f"Request failed: {str(e)}")
    
    def _hash_data(self, data: str) -> str:
        """Hash data for Meta API (SHA256)"""
        return hashlib.sha256(data.lower().strip().encode()).hexdigest()
    
    def _prepare_members_data(self, members: List[MetaMember]) -> List[str]:
        """Prepare member data for API (hash emails/phones)"""
        hashed_data = []
        for member in members:
            if member.email:
                hashed_data.append(self._hash_data(member.email))
            elif member.phone:
                # Remove non-digits and hash
                clean_phone = ''.join(filter(str.isdigit, member.phone))
                hashed_data.append(self._hash_data(clean_phone))
        return hashed_data
    
    def create_audience(self, audience: MetaAudience) -> MetaAudience:
        """Create a new custom audience"""
        if not audience.name:
            raise ValueError("Audience name is required")
        
        data = {
            "name": audience.name,
            "subtype": audience.subtype,
            "customer_file_source": audience.customer_file_source
        }
        
        if audience.description:
            data["description"] = audience.description
        
        endpoint = f"act_{self.ad_account_id}/customaudiences"
        response = self._make_request("POST", endpoint, data)
        
        audience.id = response["id"]
        return audience
    
    def add_members(self, audience_id: str, members: List[MetaMember]) -> Dict[str, Any]:
        """Add members to an audience"""
        if not members:
            raise ValueError("Members list cannot be empty")
        
        hashed_data = self._prepare_members_data(members)
        
        data = {
            "payload": {
                "schema": ["EMAIL_SHA256"] if members[0].email else ["PHONE_SHA256"],
                "data": [[item] for item in hashed_data]
            }
        }
        
        endpoint = f"{audience_id}/users"
        return self._make_request("POST", endpoint, data)
    
    def remove_members(self, audience_id: str, members: List[MetaMember]) -> Dict[str, Any]:
        """Remove members from an audience"""
        if not members:
            raise ValueError("Members list cannot be empty")
        
        hashed_data = self._prepare_members_data(members)
        
        data = {
            "payload": {
                "schema": ["EMAIL_SHA256"] if members[0].email else ["PHONE_SHA256"],
                "data": [[item] for item in hashed_data]
            }
        }
        
        endpoint = f"{audience_id}/users"
        params = {"delete": "true"}
        return self._make_request("POST", endpoint, data, params)
    
    def archive_audience(self, audience_id: str) -> Dict[str, Any]:
        """Archive (disable) an audience"""
        data = {"is_archived": True}
        endpoint = f"{audience_id}"
        return self._make_request("POST", endpoint, data)
    
    def delete_audience(self, audience_id: str) -> Dict[str, Any]:
        """Permanently delete an audience"""
        endpoint = f"{audience_id}"
        return self._make_request("DELETE", endpoint)
    
    def get_audience(self, audience_id: str) -> MetaAudience:
        """Get audience details"""
        endpoint = f"{audience_id}"
        params = {"fields": "id,name,description,subtype,approximate_count,is_archived"}
        response = self._make_request("GET", endpoint, params=params)
        
        return MetaAudience(
            id=response["id"],
            name=response.get("name", ""),
            description=response.get("description", ""),
            subtype=response.get("subtype", "CUSTOM"),
            is_archived=response.get("is_archived", False),
            approximate_count=response.get("approximate_count", 0)
        )
    
    def list_audiences(self, limit: int = 25) -> List[MetaAudience]:
        """List custom audiences"""
        endpoint = f"act_{self.ad_account_id}/customaudiences"
        params = {
            "fields": "id,name,description,subtype,approximate_count,is_archived",
            "limit": limit
        }
        response = self._make_request("GET", endpoint, params=params)
        
        audiences = []
        for item in response.get("data", []):
            audiences.append(MetaAudience(
                id=item["id"],
                name=item.get("name", ""),
                description=item.get("description", ""),
                subtype=item.get("subtype", "CUSTOM"),
                is_archived=item.get("is_archived", False),
                approximate_count=item.get("approximate_count", 0)
            ))
        
        return audiences
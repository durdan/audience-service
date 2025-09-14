from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class AuthToken:
    """Authentication token with metadata"""
    access_token: str
    refresh_token: Optional[str] = None
    expires_at: Optional[datetime] = None
    token_type: str = "Bearer"


@dataclass
class Post:
    """Social media post data"""
    id: str
    content: str
    media_urls: List[str]
    created_at: datetime
    engagement: Dict[str, int]  # likes, shares, comments, etc.
    platform_specific: Dict[str, Any] = None


@dataclass
class Analytics:
    """Analytics data for posts or account"""
    post_id: Optional[str]
    impressions: int
    engagement_rate: float
    clicks: int
    platform_metrics: Dict[str, Any]
    date_range: tuple[datetime, datetime]


class ConnectorError(Exception):
    """Base exception for connector errors"""
    pass


class AuthenticationError(ConnectorError):
    """Authentication failed"""
    pass


class RateLimitError(ConnectorError):
    """Rate limit exceeded"""
    pass


class APIError(ConnectorError):
    """General API error"""
    pass


class BaseConnector(ABC):
    """Abstract base class for social media platform connectors"""
    
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self._auth_token: Optional[AuthToken] = None
    
    @property
    @abstractmethod
    def platform_name(self) -> str:
        """Return the platform name"""
        pass
    
    @abstractmethod
    async def authenticate(self, **kwargs) -> AuthToken:
        """
        Authenticate with the platform
        
        Args:
            **kwargs: Platform-specific auth parameters
            
        Returns:
            AuthToken: Authentication token
            
        Raises:
            AuthenticationError: If authentication fails
        """
        pass
    
    @abstractmethod
    async def fetch_posts(self, limit: int = 10, **filters) -> List[Post]:
        """
        Fetch posts from the platform
        
        Args:
            limit: Maximum number of posts to fetch
            **filters: Platform-specific filters
            
        Returns:
            List[Post]: List of posts
            
        Raises:
            APIError: If API request fails
        """
        pass
    
    @abstractmethod
    async def post_content(self, content: str, media_urls: List[str] = None, **options) -> str:
        """
        Post content to the platform
        
        Args:
            content: Text content to post
            media_urls: Optional media URLs
            **options: Platform-specific posting options
            
        Returns:
            str: Posted content ID
            
        Raises:
            APIError: If posting fails
        """
        pass
    
    @abstractmethod
    async def get_analytics(self, post_id: Optional[str] = None, 
                          start_date: datetime = None, 
                          end_date: datetime = None) -> Analytics:
        """
        Get analytics data
        
        Args:
            post_id: Specific post ID (None for account analytics)
            start_date: Start date for analytics
            end_date: End date for analytics
            
        Returns:
            Analytics: Analytics data
            
        Raises:
            APIError: If analytics request fails
        """
        pass
    
    def is_authenticated(self) -> bool:
        """Check if connector is authenticated"""
        if not self._auth_token:
            return False
        
        if self._auth_token.expires_at:
            return datetime.now() < self._auth_token.expires_at
        
        return True
    
    async def refresh_token(self) -> AuthToken:
        """
        Refresh authentication token if supported
        
        Returns:
            AuthToken: New authentication token
            
        Raises:
            NotImplementedError: If platform doesn't support token refresh
            AuthenticationError: If refresh fails
        """
        raise NotImplementedError(f"{self.platform_name} doesn't support token refresh")
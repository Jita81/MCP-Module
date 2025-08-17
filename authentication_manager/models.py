"""
Authentication Manager Data Models

Defines data models for authentication tokens, user sessions, and OAuth credentials.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, Optional
from enum import Enum


class TokenType(Enum):
    """Types of authentication tokens."""
    ACCESS_TOKEN = "access_token"
    REFRESH_TOKEN = "refresh_token"
    GITHUB_TOKEN = "github_token"


class SessionStatus(Enum):
    """User session status values."""
    ACTIVE = "active"
    EXPIRED = "expired"
    INVALIDATED = "invalidated"


@dataclass
class AuthToken:
    """Authentication token model."""
    token_id: str
    user_id: str
    token_type: TokenType
    encrypted_token: str
    expires_at: datetime
    created_at: datetime
    scopes: list[str]
    
    def is_expired(self) -> bool:
        """Check if token has expired."""
        return datetime.utcnow() > self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert token to dictionary."""
        return {
            "token_id": self.token_id,
            "user_id": self.user_id,
            "token_type": self.token_type.value,
            "encrypted_token": self.encrypted_token,
            "expires_at": self.expires_at.isoformat(),
            "created_at": self.created_at.isoformat(),
            "scopes": self.scopes
        }


@dataclass
class UserSession:
    """User session model."""
    session_id: str
    user_id: str
    github_username: str
    status: SessionStatus
    created_at: datetime
    last_activity: datetime
    expires_at: datetime
    metadata: Dict[str, Any]
    
    def is_active(self) -> bool:
        """Check if session is active and not expired."""
        return (
            self.status == SessionStatus.ACTIVE and
            datetime.utcnow() < self.expires_at
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary."""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "github_username": self.github_username,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "expires_at": self.expires_at.isoformat(),
            "metadata": self.metadata
        }


@dataclass
class OAuthCredentials:
    """OAuth credentials model."""
    client_id: str
    client_secret: str
    redirect_uri: str
    scopes: list[str]
    state: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert credentials to dictionary."""
        return {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scopes": self.scopes,
            "state": self.state
        }


@dataclass
class GitHubUser:
    """GitHub user profile model."""
    github_id: int
    username: str
    email: str
    name: str
    avatar_url: str
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert GitHub user to dictionary."""
        return {
            "github_id": self.github_id,
            "username": self.username,
            "email": self.email,
            "name": self.name,
            "avatar_url": self.avatar_url,
            "created_at": self.created_at.isoformat()
        }


@dataclass
class AuthenticationResult:
    """Result of authentication operation."""
    success: bool
    user_session: Optional[UserSession]
    auth_token: Optional[AuthToken]
    error_message: Optional[str]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "user_session": self.user_session.to_dict() if self.user_session else None,
            "auth_token": self.auth_token.to_dict() if self.auth_token else None,
            "error_message": self.error_message,
            "metadata": self.metadata
        }

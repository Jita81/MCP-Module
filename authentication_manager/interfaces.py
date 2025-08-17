"""
Authentication Manager Interfaces

Defines the core interfaces for authentication operations including OAuth flows,
token management, and session handling.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from .models import AuthToken, UserSession, OAuthCredentials


class AuthenticationManagerInterface(ABC):
    """Core interface for authentication management operations."""
    
    @abstractmethod
    async def start_github_oauth(self, user_id: str, redirect_uri: str) -> Dict[str, Any]:
        """
        Start GitHub OAuth authentication flow.
        
        Args:
            user_id: Unique identifier for the user
            redirect_uri: URI to redirect after OAuth completion
            
        Returns:
            Dict containing OAuth URL and state information
            
        Raises:
            AuthenticationError: If OAuth flow cannot be initiated
        """
        pass
    
    @abstractmethod
    async def handle_oauth_callback(self, code: str, state: str) -> AuthToken:
        """
        Handle GitHub OAuth callback and exchange code for token.
        
        Args:
            code: OAuth authorization code from GitHub
            state: State parameter for CSRF protection
            
        Returns:
            AuthToken: Encrypted authentication token
            
        Raises:
            AuthenticationError: If OAuth callback handling fails
        """
        pass
    
    @abstractmethod
    async def validate_token(self, token: str, user_id: str) -> bool:
        """
        Validate authentication token for user.
        
        Args:
            token: Authentication token to validate
            user_id: User ID associated with token
            
        Returns:
            bool: True if token is valid and not expired
            
        Raises:
            TokenExpiredError: If token has expired
            InvalidTokenError: If token is invalid or corrupted
        """
        pass
    
    @abstractmethod
    async def refresh_token(self, refresh_token: str, user_id: str) -> AuthToken:
        """
        Refresh expired authentication token.
        
        Args:
            refresh_token: Refresh token for generating new auth token
            user_id: User ID for token refresh
            
        Returns:
            AuthToken: New authentication token
            
        Raises:
            AuthenticationError: If token refresh fails
        """
        pass
    
    @abstractmethod
    async def logout_user(self, user_id: str) -> bool:
        """
        Logout user and invalidate all tokens.
        
        Args:
            user_id: User ID to logout
            
        Returns:
            bool: True if logout successful
            
        Raises:
            AuthenticationError: If logout operation fails
        """
        pass


class TokenManagerInterface(ABC):
    """Interface for token encryption and management operations."""
    
    @abstractmethod
    async def encrypt_token(self, token: str) -> str:
        """Encrypt token for secure storage."""
        pass
    
    @abstractmethod
    async def decrypt_token(self, encrypted_token: str) -> str:
        """Decrypt token for use."""
        pass
    
    @abstractmethod
    async def is_token_expired(self, token: AuthToken) -> bool:
        """Check if token has expired."""
        pass


class SessionManagerInterface(ABC):
    """Interface for user session management operations."""
    
    @abstractmethod
    async def create_session(self, user_id: str, token: AuthToken) -> UserSession:
        """Create new user session."""
        pass
    
    @abstractmethod
    async def get_session(self, user_id: str) -> Optional[UserSession]:
        """Retrieve user session."""
        pass
    
    @abstractmethod
    async def invalidate_session(self, user_id: str) -> bool:
        """Invalidate user session."""
        pass

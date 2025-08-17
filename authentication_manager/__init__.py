"""
Authentication Manager Module

A CORE module for multi-user GitHub OAuth authentication and token management.
Handles secure authentication flows, token encryption, and session management.

Domain: security-management
Module Type: CORE
"""

from .authentication_manager import AuthenticationManager
from .interfaces import AuthenticationManagerInterface
from .models import AuthToken, UserSession, OAuthCredentials
from .exceptions import AuthenticationError, TokenExpiredError, InvalidTokenError
from .config import AuthenticationConfig

__version__ = "1.0.0"
__all__ = [
    "AuthenticationManager",
    "AuthenticationManagerInterface", 
    "AuthToken",
    "UserSession",
    "OAuthCredentials",
    "AuthenticationError",
    "TokenExpiredError", 
    "InvalidTokenError",
    "AuthenticationConfig"
]

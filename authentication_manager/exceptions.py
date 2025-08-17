"""
Authentication Manager Exceptions

Custom exception classes for authentication-related errors.
"""


class AuthenticationError(Exception):
    """Base exception for authentication-related errors."""
    
    def __init__(self, message: str, error_code: str = None, details: dict = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or "AUTH_ERROR"
        self.details = details or {}
    
    def to_dict(self):
        """Convert exception to dictionary for API responses."""
        return {
            "error": self.error_code,
            "message": self.message,
            "details": self.details
        }


class TokenExpiredError(AuthenticationError):
    """Exception raised when authentication token has expired."""
    
    def __init__(self, message: str = "Authentication token has expired"):
        super().__init__(message, "TOKEN_EXPIRED")


class InvalidTokenError(AuthenticationError):
    """Exception raised when authentication token is invalid or corrupted."""
    
    def __init__(self, message: str = "Invalid authentication token"):
        super().__init__(message, "INVALID_TOKEN")


class OAuthError(AuthenticationError):
    """Exception raised during OAuth flow errors."""
    
    def __init__(self, message: str, oauth_error: str = None):
        super().__init__(message, "OAUTH_ERROR", {"oauth_error": oauth_error})


class SessionExpiredError(AuthenticationError):
    """Exception raised when user session has expired."""
    
    def __init__(self, message: str = "User session has expired"):
        super().__init__(message, "SESSION_EXPIRED")


class InvalidCredentialsError(AuthenticationError):
    """Exception raised when provided credentials are invalid."""
    
    def __init__(self, message: str = "Invalid credentials provided"):
        super().__init__(message, "INVALID_CREDENTIALS")


class RateLimitExceededError(AuthenticationError):
    """Exception raised when authentication rate limit is exceeded."""
    
    def __init__(self, message: str = "Authentication rate limit exceeded", retry_after: int = None):
        super().__init__(message, "RATE_LIMIT_EXCEEDED", {"retry_after": retry_after})


class EncryptionError(AuthenticationError):
    """Exception raised during token encryption/decryption operations."""
    
    def __init__(self, message: str = "Token encryption/decryption failed"):
        super().__init__(message, "ENCRYPTION_ERROR")


class GitHubAPIError(AuthenticationError):
    """Exception raised when GitHub API operations fail."""
    
    def __init__(self, message: str, status_code: int = None, github_error: str = None):
        super().__init__(message, "GITHUB_API_ERROR", {
            "status_code": status_code,
            "github_error": github_error
        })


class ConfigurationError(AuthenticationError):
    """Exception raised when authentication configuration is invalid."""
    
    def __init__(self, message: str = "Invalid authentication configuration"):
        super().__init__(message, "CONFIGURATION_ERROR")

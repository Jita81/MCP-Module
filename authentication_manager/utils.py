"""
Authentication Manager Utilities

Utility functions for OAuth state generation, token validation,
and security operations.
"""

import secrets
import hashlib
import base64
import time
from typing import Dict, Any, Optional
from datetime import datetime, timedelta


def generate_oauth_state() -> str:
    """
    Generate secure OAuth state parameter for CSRF protection.
    
    Returns:
        str: Cryptographically secure random state string
    """
    return secrets.token_urlsafe(32)


def validate_oauth_state(state: str) -> bool:
    """
    Validate OAuth state parameter.
    
    Args:
        state: OAuth state parameter to validate
        
    Returns:
        bool: True if state is valid format
    """
    # AI_TODO: Implement state validation
    # 1. Check state format and length
    # 2. Verify state exists in Redis cache
    # 3. Check state expiry
    # 4. Remove state after validation (one-time use)
    
    return len(state) == 43 and state.replace("-", "").replace("_", "").isalnum()


def generate_token_id() -> str:
    """
    Generate unique token identifier.
    
    Returns:
        str: Unique token identifier
    """
    timestamp = str(int(time.time()))
    random_part = secrets.token_hex(16)
    return f"tok_{timestamp}_{random_part}"


def hash_token(token: str, salt: str = None) -> str:
    """
    Hash token for secure storage.
    
    Args:
        token: Token to hash
        salt: Optional salt for hashing
        
    Returns:
        str: Hashed token
    """
    if not salt:
        salt = secrets.token_hex(16)
    
    token_bytes = token.encode('utf-8')
    salt_bytes = salt.encode('utf-8')
    
    hash_obj = hashlib.pbkdf2_hmac('sha256', token_bytes, salt_bytes, 100000)
    return base64.b64encode(hash_obj).decode('utf-8')


def verify_token_hash(token: str, hashed_token: str, salt: str) -> bool:
    """
    Verify token against its hash.
    
    Args:
        token: Original token
        hashed_token: Hashed token to verify against
        salt: Salt used for hashing
        
    Returns:
        bool: True if token matches hash
    """
    computed_hash = hash_token(token, salt)
    return secrets.compare_digest(computed_hash, hashed_token)


def generate_session_id(user_id: str) -> str:
    """
    Generate unique session identifier.
    
    Args:
        user_id: User ID for session
        
    Returns:
        str: Unique session identifier
    """
    timestamp = str(int(time.time()))
    user_hash = hashlib.sha256(user_id.encode()).hexdigest()[:8]
    random_part = secrets.token_hex(8)
    return f"sess_{timestamp}_{user_hash}_{random_part}"


def is_token_format_valid(token: str) -> bool:
    """
    Validate token format.
    
    Args:
        token: Token to validate
        
    Returns:
        bool: True if token format is valid
    """
    if not token or len(token) < 32:
        return False
    
    # Check if token contains only valid characters
    valid_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")
    return all(c in valid_chars for c in token)


def calculate_token_expiry(hours: int = 1) -> datetime:
    """
    Calculate token expiry time.
    
    Args:
        hours: Hours until expiry
        
    Returns:
        datetime: Expiry timestamp
    """
    return datetime.utcnow() + timedelta(hours=hours)


def mask_sensitive_data(data: Dict[str, Any], sensitive_keys: list = None) -> Dict[str, Any]:
    """
    Mask sensitive data in dictionary for logging.
    
    Args:
        data: Dictionary containing data to mask
        sensitive_keys: List of keys to mask
        
    Returns:
        Dict with sensitive values masked
    """
    if not sensitive_keys:
        sensitive_keys = ['token', 'password', 'secret', 'key', 'client_secret']
    
    masked_data = data.copy()
    
    for key, value in masked_data.items():
        if any(sensitive_key in key.lower() for sensitive_key in sensitive_keys):
            if isinstance(value, str) and len(value) > 8:
                masked_data[key] = f"{value[:4]}...{value[-4:]}"
            else:
                masked_data[key] = "***"
    
    return masked_data


def generate_csrf_token() -> str:
    """
    Generate CSRF protection token.
    
    Returns:
        str: CSRF token
    """
    return secrets.token_urlsafe(32)


def validate_csrf_token(token: str, stored_token: str) -> bool:
    """
    Validate CSRF token.
    
    Args:
        token: Token to validate
        stored_token: Stored token to compare against
        
    Returns:
        bool: True if tokens match
    """
    return secrets.compare_digest(token, stored_token)


def rate_limit_key(user_id: str, operation: str) -> str:
    """
    Generate rate limiting key.
    
    Args:
        user_id: User identifier
        operation: Operation being rate limited
        
    Returns:
        str: Rate limiting key
    """
    return f"rate_limit:{operation}:{user_id}"


def get_current_timestamp() -> int:
    """
    Get current Unix timestamp.
    
    Returns:
        int: Current timestamp
    """
    return int(time.time())


def format_duration(seconds: int) -> str:
    """
    Format duration in human-readable format.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        str: Formatted duration
    """
    if seconds < 60:
        return f"{seconds} seconds"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} minutes"
    else:
        hours = seconds // 3600
        remaining_minutes = (seconds % 3600) // 60
        if remaining_minutes > 0:
            return f"{hours} hours {remaining_minutes} minutes"
        return f"{hours} hours"

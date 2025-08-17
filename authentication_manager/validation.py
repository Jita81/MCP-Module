"""
Authentication Manager Input Validation

Input validation functions for authentication operations.
"""

import re
from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Result of input validation."""
    is_valid: bool
    error_message: str = ""
    field_errors: Dict[str, str] = None
    
    def __post_init__(self):
        if self.field_errors is None:
            self.field_errors = {}


def validate_authentication_input(data: Dict[str, Any]) -> ValidationResult:
    """
    Validate authentication input data.
    
    Args:
        data: Input data to validate
        
    Returns:
        ValidationResult: Validation result with errors if any
    """
    errors = {}
    
    # Validate user_id
    if 'user_id' in data:
        user_id = data['user_id']
        if not user_id or not isinstance(user_id, str):
            errors['user_id'] = "User ID is required and must be a string"
        elif len(user_id) < 3 or len(user_id) > 64:
            errors['user_id'] = "User ID must be between 3 and 64 characters"
        elif not re.match(r'^[a-zA-Z0-9_-]+$', user_id):
            errors['user_id'] = "User ID can only contain alphanumeric characters, hyphens, and underscores"
    
    # Validate redirect_uri
    if 'redirect_uri' in data:
        redirect_uri = data['redirect_uri']
        if not redirect_uri or not isinstance(redirect_uri, str):
            errors['redirect_uri'] = "Redirect URI is required and must be a string"
        elif not _is_valid_url(redirect_uri):
            errors['redirect_uri'] = "Redirect URI must be a valid URL"
    
    # Validate OAuth code
    if 'code' in data:
        code = data['code']
        if not code or not isinstance(code, str):
            errors['code'] = "OAuth code is required and must be a string"
        elif len(code) < 10:
            errors['code'] = "OAuth code appears to be invalid"
    
    # Validate state parameter
    if 'state' in data:
        state = data['state']
        if not state or not isinstance(state, str):
            errors['state'] = "State parameter is required and must be a string"
        elif len(state) < 16:
            errors['state'] = "State parameter appears to be invalid"
    
    # Validate token
    if 'token' in data:
        token = data['token']
        if not token or not isinstance(token, str):
            errors['token'] = "Token is required and must be a string"
        elif len(token) < 32:
            errors['token'] = "Token appears to be invalid"
    
    if errors:
        return ValidationResult(
            is_valid=False,
            error_message="Validation failed",
            field_errors=errors
        )
    
    return ValidationResult(is_valid=True)


def _is_valid_url(url: str) -> bool:
    """
    Validate URL format.
    
    Args:
        url: URL to validate
        
    Returns:
        bool: True if URL is valid
    """
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return url_pattern.match(url) is not None


def validate_github_scopes(scopes: List[str]) -> ValidationResult:
    """
    Validate GitHub OAuth scopes.
    
    Args:
        scopes: List of OAuth scopes to validate
        
    Returns:
        ValidationResult: Validation result
    """
    valid_scopes = {
        'repo', 'repo:status', 'repo_deployment', 'public_repo', 'repo:invite',
        'security_events', 'admin:repo_hook', 'write:repo_hook', 'read:repo_hook',
        'admin:org', 'write:org', 'read:org', 'admin:public_key', 'write:public_key',
        'read:public_key', 'admin:org_hook', 'gist', 'notifications', 'user',
        'read:user', 'user:email', 'user:follow', 'project', 'read:project',
        'delete_repo', 'write:discussion', 'read:discussion'
    }
    
    invalid_scopes = [scope for scope in scopes if scope not in valid_scopes]
    
    if invalid_scopes:
        return ValidationResult(
            is_valid=False,
            error_message=f"Invalid GitHub scopes: {', '.join(invalid_scopes)}"
        )
    
    return ValidationResult(is_valid=True)


def validate_token_format(token: str) -> ValidationResult:
    """
    Validate token format and structure.
    
    Args:
        token: Token to validate
        
    Returns:
        ValidationResult: Validation result
    """
    if not token:
        return ValidationResult(is_valid=False, error_message="Token is required")
    
    if not isinstance(token, str):
        return ValidationResult(is_valid=False, error_message="Token must be a string")
    
    if len(token) < 32:
        return ValidationResult(is_valid=False, error_message="Token is too short")
    
    if len(token) > 512:
        return ValidationResult(is_valid=False, error_message="Token is too long")
    
    # Check for valid characters (base64url safe)
    if not re.match(r'^[A-Za-z0-9_-]+$', token):
        return ValidationResult(is_valid=False, error_message="Token contains invalid characters")
    
    return ValidationResult(is_valid=True)

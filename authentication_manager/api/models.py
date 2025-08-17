"""
Authentication Manager API Models

Pydantic models for API request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime


class OAuthStartResponse(BaseModel):
    """Response model for OAuth start endpoint."""
    oauth_url: str = Field(..., description="GitHub OAuth authorization URL")
    state: str = Field(..., description="CSRF protection state parameter")
    expires_in: int = Field(..., description="State expiry time in seconds")
    success: bool = Field(True, description="Operation success status")


class OAuthCallbackRequest(BaseModel):
    """Request model for OAuth callback endpoint."""
    code: str = Field(..., description="OAuth authorization code from GitHub")
    state: str = Field(..., description="CSRF protection state parameter")
    error: Optional[str] = Field(None, description="OAuth error if any")
    error_description: Optional[str] = Field(None, description="OAuth error description")


class TokenValidationRequest(BaseModel):
    """Request model for token validation endpoint."""
    token: str = Field(..., description="Authentication token to validate")
    user_id: str = Field(..., description="User ID associated with token")


class TokenRefreshRequest(BaseModel):
    """Request model for token refresh endpoint."""
    refresh_token: str = Field(..., description="Refresh token for generating new auth token")
    user_id: str = Field(..., description="User ID for token refresh")


class LogoutRequest(BaseModel):
    """Request model for logout endpoint."""
    user_id: str = Field(..., description="User ID to logout")
    invalidate_all_sessions: bool = Field(True, description="Invalidate all user sessions")


class AuthenticationResponse(BaseModel):
    """Response model for authentication operations."""
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Human-readable message")
    auth_token: Optional[Dict[str, Any]] = Field(None, description="Authentication token data")
    expires_at: Optional[str] = Field(None, description="Token expiry timestamp")
    error_code: Optional[str] = Field(None, description="Error code if operation failed")


class UserSessionResponse(BaseModel):
    """Response model for user session information."""
    session_id: str = Field(..., description="Unique session identifier")
    user_id: str = Field(..., description="User identifier")
    github_username: str = Field(..., description="GitHub username")
    status: str = Field(..., description="Session status")
    created_at: str = Field(..., description="Session creation timestamp")
    last_activity: str = Field(..., description="Last activity timestamp")
    expires_at: str = Field(..., description="Session expiry timestamp")
    is_active: bool = Field(..., description="Whether session is currently active")


class HealthCheckResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str = Field(..., description="Overall health status")
    timestamp: str = Field(..., description="Health check timestamp")
    redis_connected: bool = Field(..., description="Redis connectivity status")
    github_api_accessible: bool = Field(..., description="GitHub API accessibility")
    encryption_functional: bool = Field(..., description="Encryption system status")
    active_sessions: int = Field(0, description="Number of active user sessions")
    total_authentications: int = Field(0, description="Total authentications processed")


class ErrorResponse(BaseModel):
    """Standard error response model."""
    error: str = Field(..., description="Error code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: str = Field(..., description="Error timestamp")
    request_id: Optional[str] = Field(None, description="Request identifier for tracking")


class ValidationErrorResponse(BaseModel):
    """Response model for validation errors."""
    error: str = Field("validation_error", description="Error type")
    message: str = Field(..., description="Validation error message")
    field_errors: Dict[str, str] = Field(..., description="Field-specific error messages")
    timestamp: str = Field(..., description="Error timestamp")


class RateLimitResponse(BaseModel):
    """Response model for rate limit exceeded errors."""
    error: str = Field("rate_limit_exceeded", description="Error type")
    message: str = Field(..., description="Rate limit error message")
    retry_after: int = Field(..., description="Seconds to wait before retry")
    limit: int = Field(..., description="Rate limit threshold")
    remaining: int = Field(0, description="Remaining requests in current window")
    reset_time: str = Field(..., description="Rate limit reset timestamp")


class AuditEventResponse(BaseModel):
    """Response model for audit events."""
    event_id: str = Field(..., description="Unique event identifier")
    event_type: str = Field(..., description="Type of audit event")
    status: str = Field(..., description="Event status")
    user_id: Optional[str] = Field(None, description="User associated with event")
    timestamp: str = Field(..., description="Event timestamp")
    duration_ms: Optional[int] = Field(None, description="Operation duration in milliseconds")
    ip_address: Optional[str] = Field(None, description="Client IP address")
    success: bool = Field(..., description="Whether operation was successful")


class SecurityAlertResponse(BaseModel):
    """Response model for security alerts."""
    alert_id: str = Field(..., description="Unique alert identifier")
    alert_type: str = Field(..., description="Type of security alert")
    severity: str = Field(..., description="Alert severity level")
    user_id: Optional[str] = Field(None, description="User associated with alert")
    timestamp: str = Field(..., description="Alert timestamp")
    description: str = Field(..., description="Alert description")
    recommended_action: str = Field(..., description="Recommended response action")
    resolved: bool = Field(False, description="Whether alert has been resolved")


class MetricsResponse(BaseModel):
    """Response model for authentication metrics."""
    total_authentications: int = Field(..., description="Total authentication attempts")
    successful_authentications: int = Field(..., description="Successful authentications")
    failed_authentications: int = Field(..., description="Failed authentication attempts")
    active_sessions: int = Field(..., description="Currently active sessions")
    tokens_issued: int = Field(..., description="Total tokens issued")
    tokens_refreshed: int = Field(..., description="Total tokens refreshed")
    average_response_time_ms: float = Field(..., description="Average response time in ms")
    rate_limit_hits: int = Field(..., description="Rate limit violations")
    security_alerts: int = Field(..., description="Security alerts generated")
    uptime_seconds: int = Field(..., description="Service uptime in seconds")

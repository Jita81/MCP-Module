# Authentication Manager API Documentation

## Overview

The Authentication Manager provides secure GitHub OAuth authentication, token management, and session handling for the MCP Server system.

**Module Type:** CORE  
**Domain:** security-management  
**Performance Requirement:** < 100ms response time  
**Security Requirement:** AES-256 token encryption, OAuth 2.0 compliance  
**Scalability Requirement:** Support 10,000+ concurrent authenticated users  

## Base URL

```
/api/v1/auth
```

## Authentication Endpoints

### 1. Start GitHub OAuth Flow

**Endpoint:** `GET /api/v1/auth/github/start`

Initiates GitHub OAuth authentication flow with CSRF protection.

**Parameters:**
- `user_id` (query, required): Unique identifier for the user
- `redirect_uri` (query, required): URI to redirect after OAuth completion

**Response:**
```json
{
  "oauth_url": "https://github.com/login/oauth/authorize?client_id=...",
  "state": "cryptographically_secure_state_parameter",
  "expires_in": 600,
  "success": true
}
```

**Example:**
```bash
curl -X GET "/api/v1/auth/github/start?user_id=user123&redirect_uri=http://localhost:8000/callback"
```

### 2. Handle GitHub OAuth Callback

**Endpoint:** `POST /api/v1/auth/github/callback`

Handles GitHub OAuth callback and exchanges authorization code for encrypted access token.

**Request Body:**
```json
{
  "code": "github_authorization_code",
  "state": "csrf_protection_state_parameter"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Authentication successful",
  "auth_token": {
    "token_id": "tok_1234567890_abcdef",
    "user_id": "user123",
    "token_type": "github_token",
    "expires_at": "2024-01-01T01:00:00Z",
    "scopes": ["repo", "user:email"]
  },
  "expires_at": "2024-01-01T01:00:00Z"
}
```

### 3. Validate Authentication Token

**Endpoint:** `POST /api/v1/auth/validate`

Validates authentication token for user access control.

**Request Body:**
```json
{
  "token": "encrypted_authentication_token",
  "user_id": "user123"
}
```

**Response:**
```json
{
  "valid": true,
  "user_id": "user123",
  "validated_at": "2024-01-01T00:30:00Z"
}
```

**Error Response:**
```json
{
  "valid": false,
  "error": "token_expired",
  "message": "Authentication token has expired"
}
```

### 4. Refresh Authentication Token

**Endpoint:** `POST /api/v1/auth/refresh`

Refreshes expired authentication token using refresh token.

**Request Body:**
```json
{
  "refresh_token": "encrypted_refresh_token",
  "user_id": "user123"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Token refreshed successfully",
  "auth_token": {
    "token_id": "tok_new_token_id",
    "user_id": "user123",
    "token_type": "access_token",
    "expires_at": "2024-01-01T02:00:00Z",
    "scopes": ["repo", "user:email"]
  },
  "expires_at": "2024-01-01T02:00:00Z"
}
```

### 5. Logout User

**Endpoint:** `POST /api/v1/auth/logout`

Logs out user and invalidates all authentication tokens.

**Request Body:**
```json
{
  "user_id": "user123",
  "invalidate_all_sessions": true
}
```

**Response:**
```json
{
  "success": true,
  "message": "User logged out successfully",
  "user_id": "user123",
  "logged_out_at": "2024-01-01T00:45:00Z"
}
```

## Utility Endpoints

### Health Check

**Endpoint:** `GET /api/v1/auth/health`

Returns authentication service health status and metrics.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "redis_connected": true,
  "github_api_accessible": true,
  "encryption_functional": true,
  "active_sessions": 150,
  "total_authentications": 1250
}
```

### Get User Session

**Endpoint:** `GET /api/v1/auth/session/{user_id}`

Retrieves active session information for specified user.

**Response:**
```json
{
  "session_found": true,
  "session": {
    "session_id": "sess_1234567890_abc123_def456",
    "user_id": "user123",
    "github_username": "octocat",
    "status": "active",
    "created_at": "2024-01-01T00:00:00Z",
    "last_activity": "2024-01-01T00:30:00Z",
    "expires_at": "2024-01-02T00:00:00Z",
    "is_active": true
  }
}
```

## Error Handling

### Standard Error Response

```json
{
  "error": "error_code",
  "message": "Human-readable error message",
  "details": {
    "additional": "error details"
  },
  "timestamp": "2024-01-01T00:00:00Z",
  "request_id": "req_123456789"
}
```

### Common Error Codes

- `AUTH_ERROR`: General authentication error
- `TOKEN_EXPIRED`: Authentication token has expired
- `INVALID_TOKEN`: Token is invalid or corrupted
- `OAUTH_ERROR`: OAuth flow error
- `SESSION_EXPIRED`: User session has expired
- `RATE_LIMIT_EXCEEDED`: Rate limit exceeded
- `CONFIGURATION_ERROR`: Service configuration error

### Rate Limiting

The authentication service implements rate limiting:

- **Authentication attempts:** 60 per minute per user
- **OAuth flows:** 100 per hour per user

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1640995200
```

## Security Considerations

### Token Security
- All tokens are encrypted using AES-256
- Tokens include expiry timestamps
- Refresh tokens are rotated on use
- Revoked tokens are maintained in blacklist

### CSRF Protection
- OAuth flows use cryptographically secure state parameters
- State parameters are single-use and time-limited
- All state transitions are validated

### Session Security
- Sessions are isolated per user
- Session data is encrypted in Redis
- Automatic session cleanup for expired sessions
- Security event logging for audit trails

### Rate Limiting
- Per-user rate limits prevent abuse
- Exponential backoff for repeated violations
- IP-based rate limiting for additional protection

## Integration Examples

### Python Client Example

```python
import httpx
import asyncio

async def authenticate_user(user_id: str):
    async with httpx.AsyncClient() as client:
        # Start OAuth flow
        response = await client.get(
            "/api/v1/auth/github/start",
            params={"user_id": user_id, "redirect_uri": "http://localhost:8000/callback"}
        )
        oauth_data = response.json()
        
        # User completes OAuth flow and returns with code
        # Handle callback (in real app, this would be in callback handler)
        callback_response = await client.post(
            "/api/v1/auth/github/callback",
            json={"code": "received_code", "state": oauth_data["state"]}
        )
        
        auth_result = callback_response.json()
        return auth_result["auth_token"]

# Usage
token = asyncio.run(authenticate_user("user123"))
```

### JavaScript Client Example

```javascript
// Start OAuth flow
const startOAuth = async (userId) => {
  const response = await fetch(`/api/v1/auth/github/start?user_id=${userId}&redirect_uri=${encodeURIComponent(window.location.origin + '/callback')}`);
  const data = await response.json();
  
  // Redirect user to GitHub OAuth
  window.location.href = data.oauth_url;
};

// Handle OAuth callback (in callback page)
const handleCallback = async (code, state) => {
  const response = await fetch('/api/v1/auth/github/callback', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code, state })
  });
  
  const result = await response.json();
  if (result.success) {
    localStorage.setItem('auth_token', JSON.stringify(result.auth_token));
    return result.auth_token;
  }
  throw new Error(result.message);
};
```

## Monitoring and Metrics

### Health Check Monitoring

Monitor the `/health` endpoint for service availability:

```bash
# Check service health
curl -X GET /api/v1/auth/health

# Expected healthy response
{
  "status": "healthy",
  "redis_connected": true,
  "github_api_accessible": true,
  "encryption_functional": true
}
```

### Performance Metrics

Key metrics to monitor:
- Authentication response times (< 100ms requirement)
- Token validation performance
- OAuth flow completion rates
- Active session counts
- Rate limit hit rates
- Security alert frequencies

### Audit Trail

All authentication operations are logged with:
- User identification
- Operation timestamps
- IP addresses and user agents
- Success/failure status
- Performance metrics
- Security events

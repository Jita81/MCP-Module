# Authentication Manager - AI Implementation Guide

## 🎯 Module Overview

**Module Type:** CORE  
**Domain:** security-management  
**Complexity:** MEDIUM (1-2 weeks)  
**Framework Provided:** ~15k tokens of infrastructure  
**AI Implementation Required:** ~45k tokens of business logic  

## 📋 What's Already Implemented (Framework)

The framework provides complete scaffolding:

✅ **Module Structure** - Complete directory organization  
✅ **Interface Definitions** - All required interfaces and contracts  
✅ **Data Models** - AuthToken, UserSession, OAuthCredentials models  
✅ **Exception Classes** - Comprehensive error handling system  
✅ **Configuration System** - Environment-based configuration  
✅ **API Routes** - FastAPI endpoints with proper validation  
✅ **Test Structure** - TDD test files with comprehensive test cases  
✅ **Audit Trail System** - Security event logging framework  
✅ **Utility Functions** - Helper functions for common operations  
✅ **Documentation** - Complete API documentation  

## 🚀 What You Need to Implement

### 1. GitHub OAuth Integration (Priority: HIGH)

**File:** `authentication_manager/authentication_manager.py`

**Method:** `start_github_oauth()`
```python
# AI_TODO: Implement GitHub OAuth flow initiation
# 1. Generate secure state parameter for CSRF protection
# 2. Build GitHub OAuth authorization URL
# 3. Store state and user mapping in Redis with TTL
# 4. Return OAuth URL and state information

# Example implementation structure:
async def start_github_oauth(self, user_id: str, redirect_uri: str) -> Dict[str, Any]:
    # Generate CSRF-safe state
    state = secrets.token_urlsafe(32)
    
    # Store state in Redis with 10-minute TTL
    await self.redis_client.setex(f"oauth_state:{state}", 600, user_id)
    
    # Build GitHub OAuth URL
    oauth_url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={self.config.github_client_id}"
        f"&redirect_uri={redirect_uri}"
        f"&scope={','.join(self.config.github_scopes)}"
        f"&state={state}"
    )
    
    return {"oauth_url": oauth_url, "state": state, "expires_in": 600}
```

**Method:** `handle_oauth_callback()`
```python
# AI_TODO: Implement OAuth callback handling
# 1. Validate state parameter against stored value
# 2. Exchange authorization code for access token with GitHub
# 3. Fetch user profile information from GitHub API
# 4. Encrypt and store tokens securely
# 5. Create user session
# 6. Return encrypted authentication token

# GitHub API integration example:
async def handle_oauth_callback(self, code: str, state: str) -> AuthToken:
    # Validate state
    stored_user_id = await self.redis_client.get(f"oauth_state:{state}")
    if not stored_user_id:
        raise AuthenticationError("Invalid or expired OAuth state")
    
    # Exchange code for token
    token_response = await self._exchange_code_for_token(code)
    
    # Fetch user profile
    user_profile = await self._fetch_github_user_profile(token_response["access_token"])
    
    # Create and encrypt auth token
    auth_token = await self._create_encrypted_token(
        user_id=stored_user_id.decode(),
        github_token=token_response["access_token"],
        user_profile=user_profile
    )
    
    return auth_token
```

### 2. Token Encryption/Decryption (Priority: HIGH)

**File:** `authentication_manager/authentication_manager.py`

**Requirements:**
- AES-256 encryption
- Secure key derivation
- Random IV generation
- Base64 encoding for storage

```python
# AI_TODO: Implement token encryption system
# 1. Set up AES-256 encryption with PBKDF2 key derivation
# 2. Generate random IV for each encryption
# 3. Encrypt tokens with proper padding
# 4. Base64 encode for safe storage
# 5. Implement secure decryption with error handling

# Implementation example:
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

async def encrypt_token(self, token: str) -> str:
    # Generate salt and derive key
    salt = os.urandom(16)
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(self.config.encryption_key.encode()))
    
    # Encrypt token
    f = Fernet(key)
    encrypted_token = f.encrypt(token.encode())
    
    # Combine salt and encrypted data
    return base64.urlsafe_b64encode(salt + encrypted_token).decode()

async def decrypt_token(self, encrypted_token: str) -> str:
    # Extract salt and encrypted data
    data = base64.urlsafe_b64decode(encrypted_token.encode())
    salt = data[:16]
    encrypted_data = data[16:]
    
    # Derive key
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(self.config.encryption_key.encode()))
    
    # Decrypt token
    f = Fernet(key)
    return f.decrypt(encrypted_data).decode()
```

### 3. Redis Integration (Priority: HIGH)

**File:** `authentication_manager/authentication_manager.py`

```python
# AI_TODO: Implement Redis integration for token and session storage
# 1. Set up Redis client with connection pooling
# 2. Implement token storage with TTL
# 3. Store user sessions with expiration
# 4. Handle Redis connection errors gracefully
# 5. Implement cleanup for expired data

# Redis setup example:
import aioredis
import json

async def _initialize_redis(self):
    self.redis_client = aioredis.from_url(
        self.config.redis_url,
        password=self.config.redis_password,
        db=self.config.redis_db,
        decode_responses=True
    )

async def _store_token(self, user_id: str, auth_token: AuthToken):
    token_key = f"auth_token:{user_id}"
    token_data = auth_token.to_dict()
    
    # Store with TTL based on token expiry
    ttl = int((auth_token.expires_at - datetime.utcnow()).total_seconds())
    await self.redis_client.setex(token_key, ttl, json.dumps(token_data))

async def _get_token(self, user_id: str) -> Optional[AuthToken]:
    token_key = f"auth_token:{user_id}"
    token_data = await self.redis_client.get(token_key)
    
    if token_data:
        data = json.loads(token_data)
        return AuthToken(**data)
    return None
```

### 4. GitHub API Client (Priority: MEDIUM)

**File:** `authentication_manager/github_client.py` (create new file)

```python
# AI_TODO: Create GitHub API client
# 1. Implement OAuth token exchange
# 2. Fetch user profile information
# 3. Handle GitHub API rate limits
# 4. Implement proper error handling
# 5. Add retry logic with exponential backoff

import httpx
import asyncio
from typing import Dict, Any

class GitHubAPIClient:
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://api.github.com"
    
    async def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://github.com/login/oauth/access_token",
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code
                },
                headers={"Accept": "application/json"}
            )
            response.raise_for_status()
            return response.json()
    
    async def get_user_profile(self, access_token: str) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/user",
                headers={
                    "Authorization": f"token {access_token}",
                    "Accept": "application/vnd.github.v3+json"
                }
            )
            response.raise_for_status()
            return response.json()
```

### 5. Token Validation Logic (Priority: HIGH)

**File:** `authentication_manager/authentication_manager.py`

```python
# AI_TODO: Implement token validation
# 1. Decrypt token using AES-256
# 2. Check token expiry
# 3. Validate user ID association
# 4. Verify token signature
# 5. Check against revoked tokens list
# 6. Update last activity timestamp

async def validate_token(self, token: str, user_id: str) -> bool:
    try:
        # Decrypt token
        decrypted_token = await self.decrypt_token(token)
        
        # Parse token data
        token_data = json.loads(decrypted_token)
        
        # Validate token structure
        if not self._is_valid_token_structure(token_data):
            return False
        
        # Check expiry
        expires_at = datetime.fromisoformat(token_data["expires_at"])
        if datetime.utcnow() > expires_at:
            raise TokenExpiredError()
        
        # Validate user ID
        if token_data["user_id"] != user_id:
            return False
        
        # Check revocation list
        if await self._is_token_revoked(token_data["token_id"]):
            return False
        
        # Update last activity
        await self._update_last_activity(user_id)
        
        return True
        
    except TokenExpiredError:
        raise
    except Exception as e:
        raise InvalidTokenError(f"Token validation failed: {str(e)}")
```

### 6. Session Management (Priority: MEDIUM)

**File:** `authentication_manager/session_manager.py` (create new file)

```python
# AI_TODO: Implement session management
# 1. Create user sessions with proper isolation
# 2. Store session data in Redis
# 3. Handle session expiry and cleanup
# 4. Implement session security measures
# 5. Track user activity and session metadata

class SessionManager:
    def __init__(self, redis_client, config):
        self.redis_client = redis_client
        self.config = config
    
    async def create_session(self, user_id: str, auth_token: AuthToken, 
                           github_user: GitHubUser) -> UserSession:
        session = UserSession(
            session_id=generate_session_id(user_id),
            user_id=user_id,
            github_username=github_user.username,
            status=SessionStatus.ACTIVE,
            created_at=datetime.utcnow(),
            last_activity=datetime.utcnow(),
            expires_at=datetime.utcnow() + timedelta(hours=self.config.session_expiry_hours),
            metadata={"github_id": github_user.github_id}
        )
        
        # Store in Redis
        session_key = f"session:{user_id}"
        await self.redis_client.setex(
            session_key,
            self.config.session_expiry_hours * 3600,
            json.dumps(session.to_dict())
        )
        
        return session
```

### 7. Rate Limiting (Priority: MEDIUM)

**File:** `authentication_manager/rate_limiter.py` (create new file)

```python
# AI_TODO: Implement rate limiting
# 1. Track authentication attempts per user
# 2. Implement sliding window rate limiting
# 3. Handle rate limit exceeded scenarios
# 4. Provide rate limit headers in responses
# 5. Implement exponential backoff for violations

class RateLimiter:
    def __init__(self, redis_client, config):
        self.redis_client = redis_client
        self.config = config
    
    async def check_rate_limit(self, user_id: str, operation: str) -> bool:
        key = f"rate_limit:{operation}:{user_id}"
        current_time = int(time.time())
        window_start = current_time - 60  # 1 minute window
        
        # Remove old entries
        await self.redis_client.zremrangebyscore(key, 0, window_start)
        
        # Count current requests
        current_count = await self.redis_client.zcard(key)
        
        # Check limit
        limit = self._get_limit_for_operation(operation)
        if current_count >= limit:
            return False
        
        # Add current request
        await self.redis_client.zadd(key, {str(current_time): current_time})
        await self.redis_client.expire(key, 60)
        
        return True
```

## 🧪 Testing Implementation

All test files are provided with comprehensive test cases. You need to:

1. **Run existing tests** to see what passes/fails
2. **Implement functionality** to make tests pass
3. **Add integration tests** for complete flows
4. **Performance test** to meet < 100ms requirement

```bash
# Run tests
pytest authentication_manager/tests/ -v

# Run specific test
pytest authentication_manager/tests/test_github_oauth_flow_success.py -v

# Run with coverage
pytest authentication_manager/tests/ --cov=authentication_manager --cov-report=html
```

## 🔧 Configuration

Environment variables needed:

```bash
# GitHub OAuth
GITHUB_CLIENT_ID=your_github_app_client_id
GITHUB_CLIENT_SECRET=your_github_app_client_secret
GITHUB_REDIRECT_URI=http://localhost:8000/callback
GITHUB_SCOPES=repo,user:email

# Redis
REDIS_URL=redis://localhost:6379
REDIS_PASSWORD=optional_password
REDIS_DB=0

# Security
ENCRYPTION_KEY=your_32_character_encryption_key

# Performance
TOKEN_EXPIRY_HOURS=1
SESSION_EXPIRY_HOURS=24
AUTH_RATE_LIMIT_PER_MINUTE=60
```

## 📊 Success Criteria

### Performance Requirements
- ✅ OAuth flow: < 100ms response time
- ✅ Token validation: < 100ms response time
- ✅ Token refresh: < 100ms response time

### Security Requirements
- ✅ AES-256 token encryption
- ✅ CSRF protection with state parameters
- ✅ Secure session management
- ✅ OAuth 2.0 compliance

### Scalability Requirements
- ✅ Support 10,000+ concurrent authenticated users
- ✅ Redis-based session storage for horizontal scaling
- ✅ Efficient token validation and caching

### Compliance Requirements
- ✅ GDPR compliant user data handling
- ✅ Comprehensive audit trail
- ✅ Security event logging

## 🚀 Implementation Order

1. **Redis Integration** - Set up Redis client and basic operations
2. **Token Encryption** - Implement AES-256 encryption/decryption
3. **GitHub OAuth** - Implement OAuth flow with GitHub API
4. **Token Validation** - Implement secure token validation
5. **Session Management** - Create session management system
6. **Rate Limiting** - Add rate limiting protection
7. **Error Handling** - Implement comprehensive error handling
8. **Performance Optimization** - Optimize for < 100ms requirements
9. **Security Hardening** - Add security measures and audit logging
10. **Integration Testing** - Test complete authentication flows

## 📚 Additional Resources

- [GitHub OAuth Documentation](https://docs.github.com/en/developers/apps/building-oauth-apps)
- [Cryptography Library Documentation](https://cryptography.io/en/latest/)
- [Redis Python Client](https://aioredis.readthedocs.io/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)

## 🔍 Code Review Checklist

Before completing implementation:

- [ ] All TDD tests pass
- [ ] Performance requirements met (< 100ms)
- [ ] Security requirements implemented (AES-256, CSRF protection)
- [ ] Error handling covers all edge cases
- [ ] Rate limiting prevents abuse
- [ ] Audit trail captures all security events
- [ ] Configuration is environment-based
- [ ] Documentation is complete and accurate
- [ ] Code follows security best practices
- [ ] Integration tests cover complete flows

## 💡 Implementation Tips

1. **Start with tests** - Run existing tests to understand expected behavior
2. **Use async/await** - All operations should be asynchronous for performance
3. **Handle errors gracefully** - Provide meaningful error messages
4. **Log security events** - Use audit trail for all authentication operations
5. **Optimize for performance** - Cache frequently accessed data
6. **Follow security best practices** - Never log sensitive data
7. **Test thoroughly** - Include edge cases and error scenarios
8. **Monitor performance** - Track response times and optimize bottlenecks

This implementation guide provides everything needed to complete the Authentication Manager module. The framework handles all infrastructure concerns, allowing you to focus on implementing the core authentication business logic.

"""
Authentication Manager Configuration

Configuration management for authentication settings, GitHub OAuth,
and security parameters.
"""

import os
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class AuthenticationConfig:
    """Configuration for authentication manager."""
    
    # GitHub OAuth Configuration
    github_client_id: str
    github_client_secret: str
    github_redirect_uri: str
    github_scopes: List[str]
    
    # Redis Configuration
    redis_url: str
    redis_password: Optional[str]
    redis_db: int
    
    # Token Configuration
    token_expiry_hours: int
    refresh_token_expiry_days: int
    encryption_key: str
    
    # Session Configuration
    session_expiry_hours: int
    session_cleanup_interval: int
    
    # Rate Limiting Configuration
    auth_rate_limit_per_minute: int
    oauth_rate_limit_per_hour: int
    
    # Security Configuration
    csrf_token_expiry_minutes: int
    max_failed_attempts: int
    lockout_duration_minutes: int
    
    # Monitoring Configuration
    enable_metrics: bool
    metrics_port: int
    
    @classmethod
    def from_environment(cls) -> 'AuthenticationConfig':
        """
        Create configuration from environment variables.
        
        Returns:
            AuthenticationConfig: Configuration loaded from environment
            
        Raises:
            ConfigurationError: If required environment variables are missing
        """
        required_vars = [
            "GITHUB_CLIENT_ID",
            "GITHUB_CLIENT_SECRET", 
            "GITHUB_REDIRECT_URI",
            "REDIS_URL",
            "ENCRYPTION_KEY"
        ]
        
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return cls(
            # GitHub OAuth
            github_client_id=os.getenv("GITHUB_CLIENT_ID"),
            github_client_secret=os.getenv("GITHUB_CLIENT_SECRET"),
            github_redirect_uri=os.getenv("GITHUB_REDIRECT_URI"),
            github_scopes=os.getenv("GITHUB_SCOPES", "repo,user:email").split(","),
            
            # Redis
            redis_url=os.getenv("REDIS_URL"),
            redis_password=os.getenv("REDIS_PASSWORD"),
            redis_db=int(os.getenv("REDIS_DB", "0")),
            
            # Tokens
            token_expiry_hours=int(os.getenv("TOKEN_EXPIRY_HOURS", "1")),
            refresh_token_expiry_days=int(os.getenv("REFRESH_TOKEN_EXPIRY_DAYS", "30")),
            encryption_key=os.getenv("ENCRYPTION_KEY"),
            
            # Sessions
            session_expiry_hours=int(os.getenv("SESSION_EXPIRY_HOURS", "24")),
            session_cleanup_interval=int(os.getenv("SESSION_CLEANUP_INTERVAL", "3600")),
            
            # Rate Limiting
            auth_rate_limit_per_minute=int(os.getenv("AUTH_RATE_LIMIT_PER_MINUTE", "60")),
            oauth_rate_limit_per_hour=int(os.getenv("OAUTH_RATE_LIMIT_PER_HOUR", "100")),
            
            # Security
            csrf_token_expiry_minutes=int(os.getenv("CSRF_TOKEN_EXPIRY_MINUTES", "10")),
            max_failed_attempts=int(os.getenv("MAX_FAILED_ATTEMPTS", "5")),
            lockout_duration_minutes=int(os.getenv("LOCKOUT_DURATION_MINUTES", "15")),
            
            # Monitoring
            enable_metrics=os.getenv("ENABLE_METRICS", "true").lower() == "true",
            metrics_port=int(os.getenv("METRICS_PORT", "8080"))
        )
    
    def validate(self) -> bool:
        """
        Validate configuration settings.
        
        Returns:
            bool: True if configuration is valid
            
        Raises:
            ConfigurationError: If configuration is invalid
        """
        # AI_TODO: Implement configuration validation
        # 1. Validate GitHub OAuth settings
        # 2. Test Redis connectivity
        # 3. Verify encryption key format
        # 4. Check rate limiting values
        # 5. Validate security settings
        
        return True
    
    def to_dict(self) -> dict:
        """Convert configuration to dictionary (excluding secrets)."""
        return {
            "github_client_id": self.github_client_id,
            "github_redirect_uri": self.github_redirect_uri,
            "github_scopes": self.github_scopes,
            "redis_db": self.redis_db,
            "token_expiry_hours": self.token_expiry_hours,
            "refresh_token_expiry_days": self.refresh_token_expiry_days,
            "session_expiry_hours": self.session_expiry_hours,
            "auth_rate_limit_per_minute": self.auth_rate_limit_per_minute,
            "oauth_rate_limit_per_hour": self.oauth_rate_limit_per_hour,
            "enable_metrics": self.enable_metrics,
            "metrics_port": self.metrics_port
        }

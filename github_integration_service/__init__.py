"""
GitHub Integration Service

An INTEGRATION module for complete GitHub API operations including repository
management, branch operations, and file uploads with rate limiting.

Domain: external-integrations
Module Type: INTEGRATION
"""

from .github_integration_service import GitHubIntegrationService
from .interfaces import GitHubIntegrationInterface
from .models import GitHubRepository, GitHubBranch, GitHubFile, GitHubOperation
from .exceptions import GitHubAPIError, RateLimitError, RepositoryError

__version__ = "1.0.0"
__all__ = [
    "GitHubIntegrationService",
    "GitHubIntegrationInterface",
    "GitHubRepository",
    "GitHubBranch", 
    "GitHubFile",
    "GitHubOperation",
    "GitHubAPIError",
    "RateLimitError",
    "RepositoryError"
]

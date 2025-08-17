"""
Module Generator Core Exceptions

Custom exception classes for module generation errors.
"""


class GenerationError(Exception):
    """Base exception for module generation errors."""
    pass


class TemplateError(GenerationError):
    """Exception raised during template processing."""
    pass


class ValidationError(GenerationError):
    """Exception raised during specification validation."""
    pass


class FileSystemError(GenerationError):
    """Exception raised during file system operations."""
    pass

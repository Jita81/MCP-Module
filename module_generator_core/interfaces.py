"""
Module Generator Core Interfaces

Defines the core interfaces for module generation operations.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from .models import ModuleSpec, GeneratedModule


class ModuleGeneratorInterface(ABC):
    """Core interface for module generation operations."""
    
    @abstractmethod
    async def generate_from_spec(self, spec: Dict[str, Any]) -> GeneratedModule:
        """Generate complete module from JSON specification."""
        pass
    
    @abstractmethod
    async def generate_system(self, modules: List[Dict[str, Any]]) -> Dict[str, GeneratedModule]:
        """Generate multi-module system from specifications."""
        pass
    
    @abstractmethod
    async def validate_specification(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Validate JSON specification before generation."""
        pass
    
    @abstractmethod
    async def preview_structure(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Preview module structure without generation."""
        pass

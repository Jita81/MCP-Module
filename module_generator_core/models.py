"""
Module Generator Core Data Models

Defines data models for module specifications and generated modules.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional
from datetime import datetime


@dataclass
class ModuleSpec:
    """Module specification model."""
    microservice_type: str
    domain: str
    module_type: str
    tdd_tests: List[Dict[str, Any]]
    requirements: Dict[str, Any]
    infrastructure: Dict[str, Any]
    apis: Dict[str, Any]


@dataclass
class GeneratedModule:
    """Generated module model."""
    name: str
    module_type: str
    files: Dict[str, str]  # filename -> content
    specification: Dict[str, Any]
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()


@dataclass
class TemplateContext:
    """Template rendering context."""
    module_name: str
    module_type: str
    domain: str
    variables: Dict[str, Any]

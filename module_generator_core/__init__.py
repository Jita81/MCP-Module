"""
Module Generator Core

A CORE module for generating complete module structures from JSON specifications.
Handles template processing, file generation, and AI completion guide creation.

Domain: code-generation
Module Type: CORE
"""

from .module_generator_core import ModuleGeneratorCore
from .interfaces import ModuleGeneratorInterface
from .models import ModuleSpec, GeneratedModule, TemplateContext
from .exceptions import GenerationError, TemplateError, ValidationError

__version__ = "1.0.0"
__all__ = [
    "ModuleGeneratorCore",
    "ModuleGeneratorInterface",
    "ModuleSpec",
    "GeneratedModule", 
    "TemplateContext",
    "GenerationError",
    "TemplateError",
    "ValidationError"
]

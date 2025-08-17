"""
MCP Module - Integration Layer for Standardized Modules Framework

This module provides the integration layer for MCP (Model Context Protocol) communication,
serving as the foundation for all MCP-based modules in the framework.

Type: INTEGRATION
Domain: mcp-communication  
Framework: Standardized Modules Framework v1.0.0
"""

from .core import MCPModule
from .interface import MCPModuleInterface
from .types import (
    MCPModuleConfig,
    MCPModuleRequest,
    MCPModuleResponse,
    OperationResult,
    MCPConnectionConfig,
    MCPMessage,
    MCPError
)

__version__ = "1.0.0"
__author__ = "Standardized Modules Framework"
__description__ = "MCP Integration Layer Module"

__all__ = [
    "MCPModule",
    "MCPModuleInterface", 
    "MCPModuleConfig",
    "MCPModuleRequest",
    "MCPModuleResponse",
    "OperationResult",
    "MCPConnectionConfig",
    "MCPMessage",
    "MCPError"
]

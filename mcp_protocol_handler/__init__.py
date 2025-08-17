"""
MCP Protocol Handler

A TECHNICAL module for handling Model Context Protocol communication,
tool registration, and WebSocket/HTTP transport management.

Domain: protocol-management
Module Type: TECHNICAL
"""

from .mcp_protocol_handler import MCPProtocolHandler
from .interfaces import MCPProtocolInterface, ToolRegistryInterface
from .models import MCPTool, MCPResource, MCPMessage, MCPResponse
from .exceptions import MCPProtocolError, ToolRegistrationError, TransportError

__version__ = "1.0.0"
__all__ = [
    "MCPProtocolHandler",
    "MCPProtocolInterface",
    "ToolRegistryInterface",
    "MCPTool",
    "MCPResource",
    "MCPMessage", 
    "MCPResponse",
    "MCPProtocolError",
    "ToolRegistrationError",
    "TransportError"
]

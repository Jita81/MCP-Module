"""
Interface definition for MCP Module
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, AsyncContextManager
from .types import (
    MCPModuleConfig, 
    MCPModuleRequest, 
    MCPModuleResponse, 
    OperationResult,
    MCPMessage,
    MCPConnectionState,
    ConnectionMetrics,
    AuditEvent
)

class MCPModuleInterface(ABC):
    """
    Interface for MCP Module - INTEGRATION type
    
    Defines the contract for MCP (Model Context Protocol) integration modules
    that provide fault-tolerant communication with external MCP services.
    """
    
    @abstractmethod
    def initialize(self) -> OperationResult:
        """
        Initialize the MCP module with connection setup
        
        Returns:
            OperationResult indicating initialization success or failure
        """
        pass
    
    @abstractmethod
    async def call_external_service(self, request: MCPModuleRequest) -> OperationResult[MCPModuleResponse]:
        """
        Make a call to the external MCP service with fault tolerance
        
        Args:
            request: MCP request data with operation and parameters
            
        Returns:
            OperationResult containing MCP response or error details
        """
        pass
    
    @abstractmethod
    async def send_message(self, message: MCPMessage) -> OperationResult[MCPMessage]:
        """
        Send a message via MCP protocol
        
        Args:
            message: MCP message to send
            
        Returns:
            OperationResult containing response message or error
        """
        pass
    
    @abstractmethod
    async def receive_message(self, timeout: Optional[float] = None) -> OperationResult[MCPMessage]:
        """
        Receive a message from MCP service
        
        Args:
            timeout: Optional timeout for receiving message
            
        Returns:
            OperationResult containing received message or timeout error
        """
        pass
    
    @abstractmethod
    async def batch_operation(self, requests: List[MCPModuleRequest]) -> OperationResult[List[MCPModuleResponse]]:
        """
        Execute multiple MCP operations in batch
        
        Args:
            requests: List of MCP requests to execute
            
        Returns:
            OperationResult containing list of responses or batch error
        """
        pass
    
    @abstractmethod
    def get_connection_state(self) -> MCPConnectionState:
        """
        Get current MCP connection state
        
        Returns:
            Current connection state enum value
        """
        pass
    
    @abstractmethod
    async def establish_connection(self) -> OperationResult:
        """
        Establish connection to MCP service with retry logic
        
        Returns:
            OperationResult indicating connection success or failure
        """
        pass
    
    @abstractmethod
    async def close_connection(self) -> OperationResult:
        """
        Gracefully close MCP connection
        
        Returns:
            OperationResult indicating closure success or failure
        """
        pass
    
    @abstractmethod
    def get_circuit_breaker_state(self) -> str:
        """
        Get current circuit breaker state for fault tolerance
        
        Returns:
            String representation of circuit breaker state
        """
        pass
    
    @abstractmethod
    def reset_circuit_breaker(self) -> OperationResult:
        """
        Manually reset circuit breaker to closed state
        
        Returns:
            OperationResult indicating reset success or failure
        """
        pass
    
    @abstractmethod
    def get_connection_metrics(self) -> ConnectionMetrics:
        """
        Get detailed connection and performance metrics
        
        Returns:
            ConnectionMetrics object with performance data
        """
        pass
    
    @abstractmethod
    def get_audit_trail(self, operation_id: Optional[str] = None) -> List[AuditEvent]:
        """
        Retrieve audit trail events
        
        Args:
            operation_id: Optional filter by specific operation
            
        Returns:
            List of audit events matching criteria
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> OperationResult[Dict[str, Any]]:
        """
        Perform comprehensive health check of MCP integration
        
        Returns:
            OperationResult containing health status details
        """
        pass
    
    @abstractmethod
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get current health status of the module
        
        Returns:
            Dictionary containing health status information
        """
        pass
    
    @abstractmethod
    def shutdown(self) -> OperationResult:
        """
        Gracefully shutdown the MCP module
        
        Returns:
            OperationResult indicating shutdown success or failure
        """
        pass
    
    @abstractmethod
    async def __aenter__(self) -> 'MCPModuleInterface':
        """
        Async context manager entry
        
        Returns:
            Self for use in async with statements
        """
        pass
    
    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """
        Async context manager exit with cleanup
        
        Args:
            exc_type: Exception type if any
            exc_val: Exception value if any  
            exc_tb: Exception traceback if any
        """
        pass

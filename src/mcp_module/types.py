"""
Type definitions for MCP Module
"""

from typing import Dict, Any, List, Optional, Union, Generic, TypeVar
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timezone
import uuid

T = TypeVar('T')

class MCPMessageType(Enum):
    """MCP message types"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"

class MCPConnectionState(Enum):
    """MCP connection states"""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    RECONNECTING = "reconnecting"
    ERROR = "error"

class CircuitBreakerState(Enum):
    """Circuit breaker states for fault tolerance"""
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

@dataclass
class MCPConnectionConfig:
    """Configuration for MCP connection"""
    host: str
    port: int
    timeout: float = 30.0
    max_retries: int = 3
    retry_backoff_factor: float = 2.0
    max_retry_delay: float = 60.0
    keepalive_interval: float = 30.0
    connection_pool_size: int = 10
    
    # Circuit breaker configuration
    circuit_breaker_enabled: bool = True
    failure_threshold: int = 5
    recovery_timeout: float = 60.0
    success_threshold: int = 3
    
    # Rate limiting
    rate_limit_enabled: bool = True
    max_requests_per_second: int = 100
    burst_capacity: int = 200

@dataclass
class MCPModuleConfig:
    """Configuration for MCP Module"""
    module_name: str
    connection: MCPConnectionConfig
    enable_audit_trail: bool = True
    enable_metrics: bool = True
    log_level: str = "INFO"
    environment: str = "development"
    
    # Integration-specific settings
    message_timeout: float = 30.0
    batch_size: int = 100
    enable_compression: bool = True
    enable_encryption: bool = True

@dataclass
class MCPMessage:
    """MCP protocol message"""
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    message_type: MCPMessageType = MCPMessageType.REQUEST
    method: Optional[str] = None
    params: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary for transmission"""
        return {
            "id": self.message_id,
            "type": self.message_type.value,
            "method": self.method,
            "params": self.params,
            "result": self.result,
            "error": self.error,
            "timestamp": self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MCPMessage':
        """Create message from dictionary"""
        return cls(
            message_id=data.get("id", str(uuid.uuid4())),
            message_type=MCPMessageType(data.get("type", "request")),
            method=data.get("method"),
            params=data.get("params"),
            result=data.get("result"),
            error=data.get("error"),
            timestamp=datetime.fromisoformat(data.get("timestamp", datetime.utcnow().isoformat()))
        )

@dataclass
class MCPModuleRequest:
    """Request data for MCP operations"""
    operation: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    timeout: Optional[float] = None
    priority: int = 0
    correlation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_mcp_message(self) -> MCPMessage:
        """Convert to MCP message"""
        return MCPMessage(
            message_type=MCPMessageType.REQUEST,
            method=self.operation,
            params={
                **self.parameters,
                "correlation_id": self.correlation_id,
                "priority": self.priority,
                "metadata": self.metadata
            }
        )

@dataclass
class MCPModuleResponse:
    """Response data from MCP operations"""
    success: bool
    data: Optional[Any] = None
    error_message: Optional[str] = None
    error_code: Optional[str] = None
    correlation_id: Optional[str] = None
    execution_time: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_mcp_message(cls, message: MCPMessage, execution_time: float = None) -> 'MCPModuleResponse':
        """Create response from MCP message"""
        if message.error:
            return cls(
                success=False,
                error_message=message.error.get("message"),
                error_code=message.error.get("code"),
                execution_time=execution_time,
                metadata=message.params or {}
            )
        else:
            return cls(
                success=True,
                data=message.result,
                execution_time=execution_time,
                metadata=message.params or {}
            )

@dataclass
class MCPError:
    """MCP-specific error information"""
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    correlation_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dictionary"""
        return {
            "code": self.code,
            "message": self.message,
            "details": self.details,
            "timestamp": self.timestamp.isoformat(),
            "correlation_id": self.correlation_id
        }

class OperationResult(Generic[T]):
    """Generic result wrapper for operations"""
    
    def __init__(self, success: bool, data: T = None, error: str = None, 
                 error_code: str = None, metadata: Dict[str, Any] = None):
        self.success = success
        self.data = data
        self.error = error
        self.error_code = error_code
        self.metadata = metadata or {}
        self.timestamp = datetime.now(timezone.utc)
    
    @classmethod
    def success_result(cls, data: T = None, metadata: Dict[str, Any] = None) -> 'OperationResult[T]':
        """Create successful result"""
        return cls(success=True, data=data, metadata=metadata)
    
    @classmethod
    def error_result(cls, error: str, error_code: str = None, 
                    metadata: Dict[str, Any] = None) -> 'OperationResult[T]':
        """Create error result"""
        return cls(success=False, error=error, error_code=error_code, metadata=metadata)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary"""
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "error_code": self.error_code,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat()
        }

@dataclass
class ConnectionMetrics:
    """Metrics for MCP connections"""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    average_response_time: float = 0.0
    connection_uptime: float = 0.0
    circuit_breaker_trips: int = 0
    rate_limit_hits: int = 0
    last_error: Optional[MCPError] = None
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        if self.total_requests == 0:
            return 0.0
        return (self.successful_requests / self.total_requests) * 100.0

@dataclass
class AuditEvent:
    """Audit trail event for MCP operations"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    operation_id: str = ""
    event_type: str = ""
    event_data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert audit event to dictionary"""
        return {
            "event_id": self.event_id,
            "operation_id": self.operation_id,
            "event_type": self.event_type,
            "event_data": self.event_data,
            "timestamp": self.timestamp.isoformat(),
            "user_id": self.user_id,
            "session_id": self.session_id
        }

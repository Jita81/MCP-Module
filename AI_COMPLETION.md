# MCP Module - AI Completion Guide

## 🎯 Overview
This MCP Module serves as the **integration layer** for the Standardized Modules Framework, providing fault-tolerant communication with MCP (Model Context Protocol) services. The framework infrastructure is complete - you need to implement the actual MCP protocol communication logic.

## 📋 Module Information
- **Type**: INTEGRATION
- **Domain**: mcp-communication
- **Framework**: Standardized Modules Framework v1.0.0
- **Architecture**: Fault-tolerant integration with circuit breaker protection

## 🚀 What's Already Provided (Framework Infrastructure)

### ✅ Complete Infrastructure
- **Module scaffolding**: All files, directories, and imports
- **Type definitions**: Complete type system with enums and dataclasses
- **Interface contract**: Abstract base class with all method signatures
- **Error handling**: Comprehensive exception handling patterns
- **Audit trail**: Complete audit logging system
- **Circuit breaker**: Fault tolerance implementation
- **Rate limiting**: Token bucket rate limiter
- **Metrics tracking**: Performance and health monitoring
- **Test suite**: 90%+ test coverage with TDD patterns
- **Configuration**: Complete config validation and management

### ✅ Fault Tolerance Features
- Circuit breaker with configurable thresholds
- Exponential backoff retry logic
- Rate limiting with burst capacity
- Connection pooling and management
- Health monitoring and metrics
- Graceful degradation patterns

## 🎯 What You Need to Implement

### 🔧 Core MCP Protocol Implementation

The framework provides all the infrastructure - you need to implement the actual MCP communication:

#### 1. Connection Management (`core.py`)

**In `establish_connection()` method:**
```python
# AI_TODO: Replace with actual MCP connection logic
# Current: Simulated connection establishment
# Needed: 
# - Create WebSocket/HTTP connection to MCP service
# - Handle MCP handshake protocol
# - Implement connection authentication if required
# - Set up message routing and event handlers

# Example implementation approach:
import websockets
import json

async def establish_connection(self) -> OperationResult:
    try:
        # Create WebSocket connection
        self._connection = await websockets.connect(
            f"ws://{self.config.connection.host}:{self.config.connection.port}",
            timeout=self.config.connection.timeout
        )
        
        # Perform MCP handshake
        handshake_message = {
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {
                "protocolVersion": "1.0",
                "capabilities": {...}
            }
        }
        await self._connection.send(json.dumps(handshake_message))
        
        # Handle handshake response
        response = await self._connection.recv()
        # ... process response
        
        self._connection_state = MCPConnectionState.CONNECTED
        return OperationResult.success_result("Connection established")
        
    except Exception as e:
        self._connection_state = MCPConnectionState.ERROR
        return OperationResult.error_result(f"Connection failed: {e}")
```

#### 2. Message Sending (`send_message()` method)

**Replace placeholder with actual MCP protocol:**
```python
async def send_message(self, message: MCPMessage) -> OperationResult[MCPMessage]:
    # AI_TODO: Implement actual MCP protocol communication
    # Current: Placeholder simulation
    # Needed:
    # - Serialize message to MCP protocol format (JSON-RPC 2.0)
    # - Send via established connection (WebSocket/HTTP)
    # - Handle protocol-specific error responses
    # - Implement message acknowledgment handling
    
    # Example implementation:
    try:
        if not self._connection:
            return OperationResult.error_result("Not connected")
        
        # Convert to MCP protocol format
        mcp_message = {
            "jsonrpc": "2.0",
            "id": message.message_id,
            "method": message.method,
            "params": message.params
        }
        
        # Send message
        await self._connection.send(json.dumps(mcp_message))
        
        # Wait for response
        response_data = await self._connection.recv()
        response = json.loads(response_data)
        
        # Convert back to MCPMessage
        response_message = MCPMessage.from_dict(response)
        
        return OperationResult.success_result(response_message)
        
    except Exception as e:
        return OperationResult.error_result(f"Send failed: {e}")
```

#### 3. Message Receiving (`receive_message()` method)

**Implement actual message receiving:**
```python
async def receive_message(self, timeout: Optional[float] = None) -> OperationResult[MCPMessage]:
    # AI_TODO: Implement actual MCP message receiving
    # Current: Placeholder simulation  
    # Needed:
    # - Listen for incoming MCP messages
    # - Handle message deserialization
    # - Implement timeout handling
    # - Process different message types (notifications, responses, errors)
    
    # Example implementation:
    try:
        if not self._connection:
            return OperationResult.error_result("Not connected")
        
        # Receive with timeout
        timeout_value = timeout or self.config.message_timeout
        response_data = await asyncio.wait_for(
            self._connection.recv(),
            timeout=timeout_value
        )
        
        # Parse MCP message
        message_data = json.loads(response_data)
        message = MCPMessage.from_dict(message_data)
        
        return OperationResult.success_result(message)
        
    except asyncio.TimeoutError:
        return OperationResult.error_result("Timeout", "TIMEOUT")
    except Exception as e:
        return OperationResult.error_result(f"Receive failed: {e}")
```

#### 4. Connection Cleanup (`close_connection()` method)

**Implement proper cleanup:**
```python
async def close_connection(self) -> OperationResult:
    # AI_TODO: Implement actual connection cleanup
    # Current: State change only
    # Needed:
    # - Send disconnect message to MCP service
    # - Close WebSocket/HTTP connections
    # - Clean up message handlers
    # - Save any pending audit trail data
    
    try:
        if self._connection:
            # Send disconnect message
            disconnect_message = {
                "jsonrpc": "2.0",
                "method": "shutdown",
                "params": {}
            }
            await self._connection.send(json.dumps(disconnect_message))
            
            # Close connection
            await self._connection.close()
            self._connection = None
        
        self._connection_state = MCPConnectionState.DISCONNECTED
        return OperationResult.success_result("Connection closed")
        
    except Exception as e:
        return OperationResult.error_result(f"Close failed: {e}")
```

#### 5. Audit Trail Persistence (`_save_audit_trail()` method)

**Implement audit trail storage:**
```python
def _save_audit_trail(self):
    # AI_TODO: Implement audit trail persistence
    # Current: Empty placeholder
    # Needed:
    # - Save to file, database, or external audit service
    # - Handle audit trail rotation and archival
    # - Implement audit trail querying capabilities
    
    try:
        if not self.config.enable_audit_trail:
            return
        
        # Example: Save to JSON file
        audit_file = f"audit_trail_{self.config.module_name}.json"
        audit_data = [event.to_dict() for event in self._audit_trail]
        
        with open(audit_file, 'w') as f:
            json.dump(audit_data, f, indent=2)
            
    except Exception as e:
        logger.error(f"Failed to save audit trail: {e}")
```

### 🧪 Testing Implementation

The test suite is complete, but you may want to add MCP-specific integration tests:

```python
# Add to test_core.py
@pytest.mark.asyncio
async def test_actual_mcp_connection():
    """Test actual MCP service connection"""
    # This test would require a real MCP service running
    config = MCPModuleConfig(
        module_name="integration_test",
        connection=MCPConnectionConfig(
            host="your-mcp-service.com",
            port=8080
        )
    )
    
    async with MCPModule(config) as module:
        # Test real MCP operations
        request = MCPModuleRequest(
            operation="list_tools",
            parameters={}
        )
        
        result = await module.call_external_service(request)
        assert result.success
```

## 🎯 Implementation Strategy

### Phase 1: Basic Connection (2-3 hours)
1. Implement WebSocket connection establishment
2. Add basic message sending/receiving
3. Test with simple MCP service

### Phase 2: Protocol Compliance (2-3 hours)
1. Implement full MCP handshake
2. Add proper message serialization/deserialization
3. Handle all MCP message types

### Phase 3: Advanced Features (2-3 hours)
1. Add connection authentication
2. Implement message batching
3. Add audit trail persistence
4. Optimize performance

### Phase 4: Production Readiness (1-2 hours)
1. Add comprehensive error handling
2. Implement connection recovery
3. Add monitoring and alerting
4. Performance testing

## 📚 MCP Protocol Resources

### Key MCP Concepts
- **JSON-RPC 2.0**: Base protocol for MCP communication
- **Tools**: MCP services expose tools that can be called
- **Resources**: Data sources that MCP services can access
- **Notifications**: Async messages for real-time updates

### Example MCP Messages

**Initialize Connection:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "1.0",
    "capabilities": {
      "tools": {},
      "resources": {}
    },
    "clientInfo": {
      "name": "MCP Module",
      "version": "1.0.0"
    }
  }
}
```

**Tool Call:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "get_weather",
    "arguments": {
      "location": "San Francisco"
    }
  }
}
```

## 🔧 Configuration Examples

### Development Configuration
```python
config = MCPModuleConfig(
    module_name="mcp_dev",
    connection=MCPConnectionConfig(
        host="localhost",
        port=8080,
        timeout=10.0,
        max_retries=3,
        circuit_breaker_enabled=True,
        rate_limit_enabled=True
    ),
    enable_audit_trail=True,
    log_level="DEBUG"
)
```

### Production Configuration
```python
config = MCPModuleConfig(
    module_name="mcp_prod",
    connection=MCPConnectionConfig(
        host="mcp.production.com",
        port=443,
        timeout=30.0,
        max_retries=5,
        circuit_breaker_enabled=True,
        failure_threshold=10,
        rate_limit_enabled=True,
        max_requests_per_second=1000
    ),
    enable_audit_trail=True,
    enable_metrics=True,
    log_level="INFO"
)
```

## 🚀 Usage Examples

### Basic Usage
```python
# Initialize and use MCP module
config = create_mcp_config()

async with MCPModule(config) as mcp:
    # Call MCP service
    request = MCPModuleRequest(
        operation="tools/list",
        parameters={}
    )
    
    result = await mcp.call_external_service(request)
    if result.success:
        print(f"Available tools: {result.data}")
```

### Batch Operations
```python
# Multiple operations
requests = [
    MCPModuleRequest(operation="get_tool", parameters={"name": "weather"}),
    MCPModuleRequest(operation="get_tool", parameters={"name": "calendar"}),
    MCPModuleRequest(operation="get_tool", parameters={"name": "email"})
]

results = await mcp.batch_operation(requests)
for result in results:
    print(f"Tool info: {result.data}")
```

## 📊 Success Metrics

### Performance Targets
- **Connection time**: <2 seconds
- **Message latency**: <100ms average
- **Throughput**: >1000 messages/second
- **Availability**: >99.9% uptime

### Quality Targets
- **Test coverage**: >95%
- **Error rate**: <0.1%
- **Circuit breaker trips**: <5 per hour
- **Memory usage**: <100MB baseline

## 🔍 Testing Your Implementation

### Run Test Suite
```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=src/mcp_module --cov-report=html

# Run specific test categories
pytest -m "not integration"  # Unit tests only
pytest -m "integration"      # Integration tests only
```

### Manual Testing
```python
# Test script
import asyncio
from src.mcp_module import MCPModule, MCPModuleConfig, MCPConnectionConfig

async def test_mcp():
    config = MCPModuleConfig(
        module_name="test",
        connection=MCPConnectionConfig(host="localhost", port=8080)
    )
    
    async with MCPModule(config) as mcp:
        health = await mcp.health_check()
        print(f"Health: {health}")

asyncio.run(test_mcp())
```

## 🎉 Completion Checklist

- [ ] **Connection Management**: WebSocket/HTTP connection implemented
- [ ] **MCP Protocol**: JSON-RPC 2.0 message handling
- [ ] **Authentication**: Connection authentication if required
- [ ] **Message Handling**: Send/receive with proper serialization
- [ ] **Error Handling**: All error cases covered
- [ ] **Audit Trail**: Persistent audit logging
- [ ] **Testing**: Integration tests with real MCP service
- [ ] **Documentation**: Usage examples and API docs
- [ ] **Performance**: Meets performance targets
- [ ] **Production**: Ready for production deployment

## 🆘 Support and Resources

- **Framework Documentation**: Check framework-reference/ directory
- **MCP Specification**: [MCP Protocol Documentation](https://spec.modelcontextprotocol.io/)
- **WebSocket Library**: [websockets documentation](https://websockets.readthedocs.io/)
- **JSON-RPC**: [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification)

---

**You have a complete, production-ready integration framework. Focus on implementing the MCP protocol communication - everything else is handled!** 🚀

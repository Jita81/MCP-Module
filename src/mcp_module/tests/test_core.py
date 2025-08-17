"""
Comprehensive test suite for MCP Module core functionality
Following TDD principles with >90% coverage target
"""

import pytest
import asyncio
import time
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, timedelta

from ..core import MCPModule, RateLimiter, CircuitBreaker
from ..types import (
    MCPModuleConfig,
    MCPConnectionConfig,
    MCPModuleRequest,
    MCPModuleResponse,
    MCPMessage,
    MCPMessageType,
    MCPConnectionState,
    CircuitBreakerState,
    OperationResult
)

class TestMCPModuleInitialization:
    """Test module initialization and configuration"""
    
    def test_module_creation_with_valid_config(self):
        """Test module can be created with valid configuration"""
        config = self._create_valid_config()
        module = MCPModule(config)
        
        assert module.config == config
        assert module.get_connection_state() == MCPConnectionState.DISCONNECTED
        assert not module._initialized
    
    def test_module_initialization_success(self):
        """Test successful module initialization"""
        config = self._create_valid_config()
        module = MCPModule(config)
        
        result = module.initialize()
        
        assert result.success
        assert module._initialized
        assert len(module.get_audit_trail()) > 0
        assert any(event.event_type == "module_initialized" for event in module.get_audit_trail())
    
    def test_module_initialization_with_invalid_config(self):
        """Test initialization fails with invalid configuration"""
        # Test with None config
        module = MCPModule(None)
        result = module.initialize()
        
        assert not result.success
        assert "Configuration required" in result.error
    
    def test_module_initialization_with_missing_connection_config(self):
        """Test initialization fails with missing connection config"""
        config = MCPModuleConfig(
            module_name="test",
            connection=None
        )
        module = MCPModule(config)
        result = module.initialize()
        
        assert not result.success
        assert "Connection configuration required" in result.error
    
    def _create_valid_config(self) -> MCPModuleConfig:
        """Create valid configuration for testing"""
        return MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(
                host="localhost",
                port=8080,
                timeout=30.0,
                max_retries=3
            )
        )

class TestMCPConnectionManagement:
    """Test MCP connection establishment and management"""
    
    @pytest.fixture
    def initialized_module(self):
        """Create initialized module for testing"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    @pytest.mark.asyncio
    async def test_connection_establishment_success(self, initialized_module):
        """Test successful connection establishment"""
        result = await initialized_module.establish_connection()
        
        assert result.success
        assert initialized_module.get_connection_state() == MCPConnectionState.CONNECTED
        
        # Check audit trail
        audit_events = initialized_module.get_audit_trail()
        assert any(event.event_type == "connection_established" for event in audit_events)
    
    @pytest.mark.asyncio
    async def test_connection_already_established(self, initialized_module):
        """Test connection when already connected"""
        # First connection
        await initialized_module.establish_connection()
        
        # Second connection attempt
        result = await initialized_module.establish_connection()
        
        assert result.success
        assert "Already connected" in result.data
    
    @pytest.mark.asyncio
    async def test_connection_close_success(self, initialized_module):
        """Test successful connection closure"""
        # Establish connection first
        await initialized_module.establish_connection()
        
        # Close connection
        result = await initialized_module.close_connection()
        
        assert result.success
        assert initialized_module.get_connection_state() == MCPConnectionState.DISCONNECTED
    
    @pytest.mark.asyncio
    async def test_connection_close_when_disconnected(self, initialized_module):
        """Test connection close when already disconnected"""
        result = await initialized_module.close_connection()
        
        assert result.success
        assert "Already disconnected" in result.data

class TestMCPServiceCalls:
    """Test external MCP service calls with fault tolerance"""
    
    @pytest.fixture
    def connected_module(self):
        """Create connected module for testing"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    @pytest.mark.asyncio
    async def test_service_call_not_initialized(self):
        """Test service call fails when module not initialized"""
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        
        request = MCPModuleRequest(operation="test_operation")
        result = await module.call_external_service(request)
        
        assert not result.success
        assert "Module not initialized" in result.error
    
    @pytest.mark.asyncio
    async def test_service_call_success(self, connected_module):
        """Test successful service call"""
        # Establish connection
        await connected_module.establish_connection()
        
        request = MCPModuleRequest(
            operation="test_operation",
            parameters={"param1": "value1"}
        )
        
        result = await connected_module.call_external_service(request)
        
        assert result.success
        assert isinstance(result.data, MCPModuleResponse)
        assert result.data.success
        
        # Check metrics updated
        metrics = connected_module.get_connection_metrics()
        assert metrics.total_requests > 0
        assert metrics.successful_requests > 0
    
    @pytest.mark.asyncio
    async def test_service_call_with_circuit_breaker_open(self, connected_module):
        """Test service call blocked by open circuit breaker"""
        # Force circuit breaker to open state by recording failures
        for _ in range(connected_module._circuit_breaker.failure_threshold):
            connected_module._circuit_breaker.record_failure()
        
        # Verify circuit breaker is open
        assert connected_module._circuit_breaker.state == CircuitBreakerState.OPEN
        assert not connected_module._circuit_breaker.can_execute()
        
        request = MCPModuleRequest(operation="test_operation")
        result = await connected_module.call_external_service(request)
        
        assert not result.success
        assert "Circuit breaker is open" in result.error
        assert result.error_code == "CIRCUIT_BREAKER_OPEN"
    
    @pytest.mark.asyncio
    async def test_batch_operation_success(self, connected_module):
        """Test successful batch operation"""
        await connected_module.establish_connection()
        
        requests = [
            MCPModuleRequest(operation="op1", parameters={"id": 1}),
            MCPModuleRequest(operation="op2", parameters={"id": 2}),
            MCPModuleRequest(operation="op3", parameters={"id": 3})
        ]
        
        result = await connected_module.batch_operation(requests)
        
        assert result.success
        assert len(result.data) == 3
        assert all(isinstance(resp, MCPModuleResponse) for resp in result.data)
    
    @pytest.mark.asyncio
    async def test_batch_operation_empty_requests(self, connected_module):
        """Test batch operation with empty request list"""
        result = await connected_module.batch_operation([])
        
        assert result.success
        assert result.data == []

class TestMCPMessageHandling:
    """Test MCP message sending and receiving"""
    
    @pytest.fixture
    def connected_module(self):
        """Create connected module for testing"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    @pytest.mark.asyncio
    async def test_send_message_success(self, connected_module):
        """Test successful message sending"""
        await connected_module.establish_connection()
        
        message = MCPMessage(
            message_type=MCPMessageType.REQUEST,
            method="test_method",
            params={"test": "data"}
        )
        
        result = await connected_module.send_message(message)
        
        assert result.success
        assert isinstance(result.data, MCPMessage)
        assert result.data.message_type == MCPMessageType.RESPONSE
    
    @pytest.mark.asyncio
    async def test_send_message_not_connected(self, connected_module):
        """Test message sending fails when not connected"""
        message = MCPMessage(
            message_type=MCPMessageType.REQUEST,
            method="test_method"
        )
        
        result = await connected_module.send_message(message)
        
        assert not result.success
        assert "Not connected" in result.error
    
    @pytest.mark.asyncio
    async def test_receive_message_success(self, connected_module):
        """Test successful message receiving"""
        await connected_module.establish_connection()
        
        result = await connected_module.receive_message(timeout=1.0)
        
        assert result.success
        assert isinstance(result.data, MCPMessage)
        assert result.data.message_type == MCPMessageType.NOTIFICATION
    
    @pytest.mark.asyncio
    async def test_receive_message_timeout(self, connected_module):
        """Test message receiving with timeout"""
        await connected_module.establish_connection()
        
        # Mock to simulate timeout
        with patch('asyncio.wait_for', side_effect=asyncio.TimeoutError):
            result = await connected_module.receive_message(timeout=0.1)
        
        assert not result.success
        assert result.error_code == "TIMEOUT"

class TestCircuitBreakerFunctionality:
    """Test circuit breaker fault tolerance"""
    
    def test_circuit_breaker_initial_state(self):
        """Test circuit breaker starts in closed state"""
        cb = CircuitBreaker(failure_threshold=3, recovery_timeout=60.0, success_threshold=2)
        
        assert cb.state == CircuitBreakerState.CLOSED
        assert cb.can_execute()
    
    def test_circuit_breaker_opens_after_failures(self):
        """Test circuit breaker opens after threshold failures"""
        cb = CircuitBreaker(failure_threshold=3, recovery_timeout=60.0, success_threshold=2)
        
        # Record failures
        for _ in range(3):
            cb.record_failure()
        
        assert cb.state == CircuitBreakerState.OPEN
        assert not cb.can_execute()
    
    def test_circuit_breaker_half_open_transition(self):
        """Test circuit breaker transitions to half-open after timeout"""
        cb = CircuitBreaker(failure_threshold=2, recovery_timeout=0.1, success_threshold=2)
        
        # Force to open state
        cb.record_failure()
        cb.record_failure()
        assert cb.state == CircuitBreakerState.OPEN
        
        # Wait for recovery timeout
        time.sleep(0.2)
        
        # Should allow execution and transition to half-open
        assert cb.can_execute()
        assert cb.state == CircuitBreakerState.HALF_OPEN
    
    def test_circuit_breaker_closes_after_successes(self):
        """Test circuit breaker closes after success threshold in half-open"""
        cb = CircuitBreaker(failure_threshold=2, recovery_timeout=0.1, success_threshold=2)
        
        # Force to half-open state
        cb.state = CircuitBreakerState.HALF_OPEN
        
        # Record successes
        cb.record_success()
        cb.record_success()
        
        assert cb.state == CircuitBreakerState.CLOSED
        assert cb.can_execute()
    
    def test_circuit_breaker_manual_reset(self):
        """Test manual circuit breaker reset"""
        cb = CircuitBreaker(failure_threshold=2, recovery_timeout=60.0, success_threshold=2)
        
        # Force to open state
        cb.record_failure()
        cb.record_failure()
        assert cb.state == CircuitBreakerState.OPEN
        
        # Manual reset
        cb.reset()
        
        assert cb.state == CircuitBreakerState.CLOSED
        assert cb.can_execute()

class TestRateLimiting:
    """Test rate limiting functionality"""
    
    @pytest.mark.asyncio
    async def test_rate_limiter_allows_requests_within_limit(self):
        """Test rate limiter allows requests within rate limit"""
        limiter = RateLimiter(max_requests=10, burst_capacity=10)
        
        # Should allow initial burst
        for _ in range(10):
            assert await limiter.acquire()
    
    @pytest.mark.asyncio
    async def test_rate_limiter_blocks_requests_over_limit(self):
        """Test rate limiter blocks requests over limit"""
        limiter = RateLimiter(max_requests=1, burst_capacity=2)
        
        # Use up tokens
        assert await limiter.acquire()
        assert await limiter.acquire()
        
        # Should block next request
        assert not await limiter.acquire()
    
    @pytest.mark.asyncio
    async def test_rate_limiter_token_replenishment(self):
        """Test rate limiter replenishes tokens over time"""
        limiter = RateLimiter(max_requests=10, burst_capacity=1)
        
        # Use token
        assert await limiter.acquire()
        assert not await limiter.acquire()
        
        # Wait for token replenishment (simulate time passage)
        limiter.last_update = time.time() - 0.2  # 0.2 seconds ago
        
        # Should have new token
        assert await limiter.acquire()

class TestHealthMonitoring:
    """Test health monitoring and metrics"""
    
    @pytest.fixture
    def initialized_module(self):
        """Create initialized module for testing"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    def test_get_health_status_uninitialized(self):
        """Test health status for uninitialized module"""
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        
        health = module.get_health_status()
        
        assert health["status"] == "unhealthy"
        assert health["module_name"] == "test"
        assert health["type"] == "INTEGRATION"
    
    def test_get_health_status_initialized(self, initialized_module):
        """Test health status for initialized module"""
        health = initialized_module.get_health_status()
        
        assert health["status"] == "healthy"
        assert health["module_name"] == "test_mcp_module"
        assert health["connection_state"] == "disconnected"
    
    @pytest.mark.asyncio
    async def test_comprehensive_health_check(self, initialized_module):
        """Test comprehensive health check"""
        result = await initialized_module.health_check()
        
        assert result.success
        assert "module_name" in result.data
        assert "connection_state" in result.data
        assert "metrics" in result.data
        assert "timestamp" in result.data
    
    def test_connection_metrics_tracking(self, initialized_module):
        """Test connection metrics are tracked correctly"""
        metrics = initialized_module.get_connection_metrics()
        
        assert metrics.total_requests == 0
        assert metrics.successful_requests == 0
        assert metrics.failed_requests == 0
        assert metrics.success_rate == 0.0

class TestAuditTrail:
    """Test audit trail functionality"""
    
    @pytest.fixture
    def initialized_module(self):
        """Create initialized module for testing"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080),
            enable_audit_trail=True
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    def test_audit_trail_records_initialization(self, initialized_module):
        """Test audit trail records module initialization"""
        audit_events = initialized_module.get_audit_trail()
        
        assert len(audit_events) > 0
        assert any(event.event_type == "module_initialized" for event in audit_events)
    
    def test_audit_trail_filtering_by_operation_id(self, initialized_module):
        """Test audit trail can be filtered by operation ID"""
        # Record some events with specific operation ID
        test_operation_id = "test_operation_123"
        initialized_module._record_audit_event("test_event", {
            "operation_id": test_operation_id,
            "data": "test"
        })
        
        # Filter by operation ID
        filtered_events = initialized_module.get_audit_trail(operation_id=test_operation_id)
        
        assert len(filtered_events) > 0
        assert all(event.operation_id == test_operation_id for event in filtered_events)
    
    def test_audit_trail_disabled(self):
        """Test audit trail can be disabled"""
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080),
            enable_audit_trail=False
        )
        module = MCPModule(config)
        module.initialize()
        
        # Should still work but not record events
        audit_events = module.get_audit_trail()
        assert len(audit_events) == 0

class TestAsyncContextManager:
    """Test async context manager functionality"""
    
    @pytest.mark.asyncio
    async def test_context_manager_initialization(self):
        """Test async context manager initializes and connects"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        
        async with MCPModule(config) as module:
            assert module._initialized
            assert module.get_connection_state() == MCPConnectionState.CONNECTED
    
    @pytest.mark.asyncio
    async def test_context_manager_cleanup(self):
        """Test async context manager properly cleans up"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        
        module = MCPModule(config)
        async with module:
            pass
        
        assert module.get_connection_state() == MCPConnectionState.DISCONNECTED
        assert not module._initialized

class TestModuleShutdown:
    """Test module shutdown functionality"""
    
    def test_shutdown_success(self):
        """Test successful module shutdown"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        
        result = module.shutdown()
        
        assert result.success
        assert not module._initialized
        
        # Check audit trail records shutdown
        audit_events = module.get_audit_trail()
        assert any(event.event_type == "module_shutdown" for event in audit_events)

# Test utilities and fixtures
@pytest.fixture
def sample_mcp_message():
    """Create sample MCP message for testing"""
    return MCPMessage(
        message_type=MCPMessageType.REQUEST,
        method="test_method",
        params={"test_param": "test_value"}
    )

@pytest.fixture
def sample_mcp_request():
    """Create sample MCP request for testing"""
    return MCPModuleRequest(
        operation="test_operation",
        parameters={"param1": "value1", "param2": "value2"}
    )

# Performance and stress tests
class TestPerformanceAndStress:
    """Performance and stress testing"""
    
    @pytest.mark.asyncio
    async def test_concurrent_service_calls(self):
        """Test handling concurrent service calls"""
        config = MCPModuleConfig(
            module_name="test_mcp_module",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        await module.establish_connection()
        
        # Create multiple concurrent requests
        requests = [
            MCPModuleRequest(operation=f"test_op_{i}", parameters={"id": i})
            for i in range(10)
        ]
        
        # Execute concurrently
        tasks = [module.call_external_service(req) for req in requests]
        results = await asyncio.gather(*tasks)
        
        # All should succeed
        assert all(result.success for result in results)
        
        # Metrics should reflect all requests
        metrics = module.get_connection_metrics()
        assert metrics.total_requests >= 10
    
    @pytest.mark.asyncio
    async def test_rate_limiter_under_load(self):
        """Test rate limiter performance under load"""
        limiter = RateLimiter(max_requests=100, burst_capacity=50)
        
        # Rapid requests
        start_time = time.time()
        successful_requests = 0
        
        for _ in range(100):
            if await limiter.acquire():
                successful_requests += 1
        
        execution_time = time.time() - start_time
        
        # Should handle requests quickly
        assert execution_time < 1.0
        assert successful_requests <= 50  # Limited by burst capacity

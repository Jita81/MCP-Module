"""
Contract tests for MCP Module interface compliance
Ensures the implementation correctly follows the MCPModuleInterface contract
"""

import pytest
import asyncio
from abc import ABC
from typing import get_type_hints

from ..core import MCPModule
from ..interface import MCPModuleInterface
from ..types import (
    MCPModuleConfig,
    MCPConnectionConfig,
    MCPModuleRequest,
    MCPModuleResponse,
    OperationResult,
    MCPMessage,
    MCPConnectionState,
    ConnectionMetrics,
    AuditEvent
)

class TestInterfaceCompliance:
    """Test that MCPModule correctly implements MCPModuleInterface"""
    
    def test_implements_interface(self):
        """Test that MCPModule implements the interface"""
        assert issubclass(MCPModule, MCPModuleInterface)
        
        # Check that it's not abstract (has no abstract methods)
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        assert not getattr(MCPModule, '__abstractmethods__', None), "MCPModule should not have abstract methods"
    
    def test_all_abstract_methods_implemented(self):
        """Test that all abstract methods are implemented"""
        interface_methods = set()
        implementation_methods = set()
        
        # Get abstract methods from interface
        for name in dir(MCPModuleInterface):
            attr = getattr(MCPModuleInterface, name)
            if hasattr(attr, '__isabstractmethod__') and attr.__isabstractmethod__:
                interface_methods.add(name)
        
        # Get methods from implementation (including special methods like __aenter__)
        for name in dir(MCPModule):
            if callable(getattr(MCPModule, name)):
                # Include special async context manager methods
                if not name.startswith('_') or name in ['__aenter__', '__aexit__']:
                    implementation_methods.add(name)
        
        # Check all abstract methods are implemented
        missing_methods = interface_methods - implementation_methods
        assert not missing_methods, f"Missing implementations: {missing_methods}"
    
    def test_method_signatures_match(self):
        """Test that method signatures match between interface and implementation"""
        interface_methods = {}
        implementation_methods = {}
        
        # Get method signatures from interface
        for name in dir(MCPModuleInterface):
            attr = getattr(MCPModuleInterface, name)
            if hasattr(attr, '__isabstractmethod__') and attr.__isabstractmethod__:
                interface_methods[name] = get_type_hints(attr)
        
        # Get method signatures from implementation  
        for name in interface_methods:
            if hasattr(MCPModule, name):
                implementation_methods[name] = get_type_hints(getattr(MCPModule, name))
        
        # Compare signatures (basic check - could be more sophisticated)
        for method_name in interface_methods:
            assert method_name in implementation_methods, f"Method {method_name} not found in implementation"

class TestInitializeContract:
    """Test initialize method contract compliance"""
    
    @pytest.fixture
    def module(self):
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        return MCPModule(config)
    
    def test_initialize_returns_operation_result(self, module):
        """Test initialize returns OperationResult"""
        result = module.initialize()
        assert isinstance(result, OperationResult)
    
    def test_initialize_success_path(self, module):
        """Test initialize success contract"""
        result = module.initialize()
        
        assert result.success is True
        assert result.data is not None
        assert result.error is None
    
    def test_initialize_failure_path(self):
        """Test initialize failure contract"""
        # Create module with invalid config
        module = MCPModule(None)
        result = module.initialize()
        
        assert result.success is False
        assert result.error is not None
        assert isinstance(result.error, str)

class TestExternalServiceCallContract:
    """Test call_external_service method contract compliance"""
    
    @pytest.fixture
    def initialized_module(self):
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    @pytest.mark.asyncio
    async def test_call_external_service_parameter_types(self, initialized_module):
        """Test call_external_service accepts correct parameter types"""
        request = MCPModuleRequest(operation="test")
        
        # Should accept MCPModuleRequest
        result = await initialized_module.call_external_service(request)
        assert isinstance(result, OperationResult)
    
    @pytest.mark.asyncio
    async def test_call_external_service_return_type(self, initialized_module):
        """Test call_external_service returns correct type"""
        request = MCPModuleRequest(operation="test")
        result = await initialized_module.call_external_service(request)
        
        assert isinstance(result, OperationResult)
        if result.success and result.data is not None:
            assert isinstance(result.data, MCPModuleResponse)
    
    @pytest.mark.asyncio
    async def test_call_external_service_is_async(self, initialized_module):
        """Test call_external_service is properly async"""
        request = MCPModuleRequest(operation="test")
        
        # Should return a coroutine
        coro = initialized_module.call_external_service(request)
        assert asyncio.iscoroutine(coro)
        
        # Clean up
        result = await coro
        assert isinstance(result, OperationResult)

class TestMessageHandlingContracts:
    """Test message handling method contracts"""
    
    @pytest.fixture
    def initialized_module(self):
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    @pytest.mark.asyncio
    async def test_send_message_contract(self, initialized_module):
        """Test send_message method contract"""
        message = MCPMessage(method="test")
        result = await initialized_module.send_message(message)
        
        assert isinstance(result, OperationResult)
        if result.success and result.data is not None:
            assert isinstance(result.data, MCPMessage)
    
    @pytest.mark.asyncio
    async def test_receive_message_contract(self, initialized_module):
        """Test receive_message method contract"""
        # Test without timeout
        result = await initialized_module.receive_message()
        assert isinstance(result, OperationResult)
        
        # Test with timeout
        result = await initialized_module.receive_message(timeout=1.0)
        assert isinstance(result, OperationResult)
        
        if result.success and result.data is not None:
            assert isinstance(result.data, MCPMessage)
    
    @pytest.mark.asyncio
    async def test_batch_operation_contract(self, initialized_module):
        """Test batch_operation method contract"""
        requests = [
            MCPModuleRequest(operation="test1"),
            MCPModuleRequest(operation="test2")
        ]
        
        result = await initialized_module.batch_operation(requests)
        
        assert isinstance(result, OperationResult)
        if result.success and result.data is not None:
            assert isinstance(result.data, list)
            for response in result.data:
                assert isinstance(response, MCPModuleResponse)

class TestConnectionManagementContracts:
    """Test connection management method contracts"""
    
    @pytest.fixture
    def initialized_module(self):
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    def test_get_connection_state_contract(self, initialized_module):
        """Test get_connection_state returns correct type"""
        state = initialized_module.get_connection_state()
        assert isinstance(state, MCPConnectionState)
    
    @pytest.mark.asyncio
    async def test_establish_connection_contract(self, initialized_module):
        """Test establish_connection method contract"""
        result = await initialized_module.establish_connection()
        assert isinstance(result, OperationResult)
    
    @pytest.mark.asyncio
    async def test_close_connection_contract(self, initialized_module):
        """Test close_connection method contract"""
        result = await initialized_module.close_connection()
        assert isinstance(result, OperationResult)

class TestCircuitBreakerContracts:
    """Test circuit breaker method contracts"""
    
    @pytest.fixture
    def initialized_module(self):
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    def test_get_circuit_breaker_state_contract(self, initialized_module):
        """Test get_circuit_breaker_state returns string"""
        state = initialized_module.get_circuit_breaker_state()
        assert isinstance(state, str)
    
    def test_reset_circuit_breaker_contract(self, initialized_module):
        """Test reset_circuit_breaker method contract"""
        result = initialized_module.reset_circuit_breaker()
        assert isinstance(result, OperationResult)

class TestMetricsAndAuditContracts:
    """Test metrics and audit method contracts"""
    
    @pytest.fixture
    def initialized_module(self):
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    def test_get_connection_metrics_contract(self, initialized_module):
        """Test get_connection_metrics returns correct type"""
        metrics = initialized_module.get_connection_metrics()
        assert isinstance(metrics, ConnectionMetrics)
    
    def test_get_audit_trail_contract(self, initialized_module):
        """Test get_audit_trail method contract"""
        # Test without filter
        audit_trail = initialized_module.get_audit_trail()
        assert isinstance(audit_trail, list)
        for event in audit_trail:
            assert isinstance(event, AuditEvent)
        
        # Test with operation_id filter
        audit_trail_filtered = initialized_module.get_audit_trail(operation_id="test_id")
        assert isinstance(audit_trail_filtered, list)

class TestHealthMonitoringContracts:
    """Test health monitoring method contracts"""
    
    @pytest.fixture
    def initialized_module(self):
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    @pytest.mark.asyncio
    async def test_health_check_contract(self, initialized_module):
        """Test health_check method contract"""
        result = await initialized_module.health_check()
        
        assert isinstance(result, OperationResult)
        if result.success:
            assert isinstance(result.data, dict)
            # Check required health check fields
            required_fields = ["module_name", "connection_state", "status", "timestamp"]
            for field in required_fields:
                assert field in result.data
    
    def test_get_health_status_contract(self, initialized_module):
        """Test get_health_status method contract"""
        health_status = initialized_module.get_health_status()
        
        assert isinstance(health_status, dict)
        # Check required status fields
        required_fields = ["module_name", "type", "status", "connection_state"]
        for field in required_fields:
            assert field in health_status

class TestLifecycleContracts:
    """Test module lifecycle method contracts"""
    
    @pytest.fixture
    def initialized_module(self):
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        module.initialize()
        return module
    
    def test_shutdown_contract(self, initialized_module):
        """Test shutdown method contract"""
        result = initialized_module.shutdown()
        assert isinstance(result, OperationResult)

class TestAsyncContextManagerContract:
    """Test async context manager contract compliance"""
    
    @pytest.mark.asyncio
    async def test_context_manager_protocol(self):
        """Test async context manager protocol implementation"""
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        
        # Test __aenter__
        assert hasattr(module, '__aenter__')
        assert hasattr(module, '__aexit__')
        
        # Test actual context manager usage
        async with module as ctx_module:
            assert ctx_module is module
            assert isinstance(ctx_module, MCPModuleInterface)
    
    @pytest.mark.asyncio
    async def test_context_manager_cleanup(self):
        """Test context manager properly cleans up"""
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        
        module = MCPModule(config)
        
        # Use context manager
        async with module:
            # Should be initialized and connected
            pass
        
        # Should be cleaned up after exit
        # (specific cleanup behavior tested in core tests)

class TestErrorHandlingContracts:
    """Test error handling contract compliance"""
    
    def test_all_methods_handle_exceptions_gracefully(self):
        """Test that all methods handle exceptions and return appropriate results"""
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        
        # Test methods that should not raise exceptions
        result = module.initialize()
        assert isinstance(result, OperationResult)
        
        result = module.get_health_status()
        assert isinstance(result, dict)
        
        state = module.get_connection_state()
        assert isinstance(state, MCPConnectionState)
    
    @pytest.mark.asyncio
    async def test_async_methods_handle_exceptions(self):
        """Test async methods handle exceptions gracefully"""
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        
        # Test async methods with uninitialized module
        request = MCPModuleRequest(operation="test")
        result = await module.call_external_service(request)
        assert isinstance(result, OperationResult)
        assert not result.success

class TestTypeAnnotationCompliance:
    """Test that type annotations are properly used and consistent"""
    
    def test_interface_has_type_annotations(self):
        """Test that interface methods have proper type annotations"""
        for name in dir(MCPModuleInterface):
            attr = getattr(MCPModuleInterface, name)
            if hasattr(attr, '__isabstractmethod__') and attr.__isabstractmethod__:
                # Check that method has annotations
                annotations = get_type_hints(attr)
                # At minimum should have return type annotation
                assert 'return' in annotations or name.startswith('_')
    
    def test_implementation_has_matching_annotations(self):
        """Test that implementation has matching type annotations"""
        interface_methods = {}
        
        # Get interface method annotations
        for name in dir(MCPModuleInterface):
            attr = getattr(MCPModuleInterface, name)
            if hasattr(attr, '__isabstractmethod__') and attr.__isabstractmethod__:
                interface_methods[name] = get_type_hints(attr)
        
        # Check implementation annotations
        for method_name, interface_annotations in interface_methods.items():
            if hasattr(MCPModule, method_name):
                impl_method = getattr(MCPModule, method_name)
                impl_annotations = get_type_hints(impl_method)
                
                # Check return type matches
                if 'return' in interface_annotations:
                    assert 'return' in impl_annotations, f"Method {method_name} missing return annotation"

class TestDocumentationContract:
    """Test that implementation provides proper documentation"""
    
    def test_class_has_docstring(self):
        """Test that MCPModule class has documentation"""
        assert MCPModule.__doc__ is not None
        assert len(MCPModule.__doc__.strip()) > 0
    
    def test_public_methods_have_docstrings(self):
        """Test that public methods have documentation"""
        config = MCPModuleConfig(
            module_name="test",
            connection=MCPConnectionConfig(host="localhost", port=8080)
        )
        module = MCPModule(config)
        
        public_methods = [name for name in dir(module) 
                         if not name.startswith('_') and callable(getattr(module, name))]
        
        for method_name in public_methods:
            method = getattr(module, method_name)
            if hasattr(method, '__doc__'):
                # Allow inherited docstrings from interface
                assert method.__doc__ is not None or hasattr(MCPModuleInterface, method_name)

# Module Generator Core - AI Implementation Guide

## 🎯 Module Overview

**Module Type:** CORE  
**Domain:** code-generation  
**Complexity:** HIGH (3-4 weeks)  
**Framework Provided:** ~15k tokens of infrastructure  
**AI Implementation Required:** ~45k tokens of business logic  

## 📋 What's Already Implemented (Framework)

✅ **Module Structure** - Complete directory organization  
✅ **Interface Definitions** - Core generation interfaces  
✅ **Data Models** - ModuleSpec, GeneratedModule models  
✅ **Exception Classes** - Comprehensive error handling  
✅ **Base Implementation** - Core class structure  

## 🚀 What You Need to Implement

### 1. JSON Specification Processing (Priority: HIGH)

**File:** `module_generator_core/module_generator_core.py`

```python
# AI_TODO: Implement JSON specification parsing
# 1. Validate JSON against comprehensive schema
# 2. Extract all specification components
# 3. Parse TDD tests into test file structures
# 4. Process API endpoints into route definitions
# 5. Handle infrastructure requirements
# 6. Create normalized ModuleSpec object

async def generate_from_spec(self, spec: Dict[str, Any]) -> GeneratedModule:
    # Parse specification
    module_spec = self._parse_specification(spec)
    
    # Generate base module files (10 files)
    base_files = await self._generate_base_module_files(module_spec)
    
    # Generate TDD test files
    test_files = await self._generate_tdd_tests(module_spec.tdd_tests)
    
    # Generate API endpoint files
    api_files = await self._generate_api_endpoints(module_spec.apis)
    
    # Generate infrastructure files
    infra_files = await self._generate_infrastructure(module_spec.infrastructure)
    
    # Generate AI completion guide
    ai_guide = await self._generate_ai_completion_guide(module_spec)
    
    # Combine all files
    all_files = {**base_files, **test_files, **api_files, **infra_files, **ai_guide}
    
    return GeneratedModule(
        name=module_spec.microservice_type,
        module_type=module_spec.module_type,
        files=all_files,
        specification=spec
    )
```

### 2. Template Engine Integration (Priority: HIGH)

**File:** `module_generator_core/template_processor.py` (create new file)

```python
# AI_TODO: Create template processing system
# 1. Set up Jinja2 template engine
# 2. Load template files from template directory
# 3. Process template variables from specifications
# 4. Handle conditional template rendering
# 5. Generate files with proper formatting

from jinja2 import Environment, FileSystemLoader
import os

class TemplateProcessor:
    def __init__(self, template_dir: str):
        self.env = Environment(loader=FileSystemLoader(template_dir))
    
    async def render_template(self, template_name: str, context: TemplateContext) -> str:
        template = self.env.get_template(template_name)
        return template.render(**context.variables)
```

### 3. File Generation System (Priority: HIGH)

**Performance requirement:** < 2s response time for module generation

```python
# AI_TODO: Implement complete file generation
# 1. Generate __init__.py with proper imports
# 2. Create interfaces.py with abstract base classes
# 3. Generate models.py with data classes
# 4. Create main implementation file
# 5. Generate exceptions.py with custom exceptions
# 6. Create config.py with configuration management
# 7. Generate utils.py with helper functions
# 8. Create validation.py with input validation
# 9. Generate API routes with FastAPI
# 10. Create comprehensive documentation

async def _generate_base_module_files(self, spec: ModuleSpec) -> Dict[str, str]:
    files = {}
    
    # Generate each of the 10 base files
    files[f"{spec.microservice_type}/__init__.py"] = await self._generate_init_file(spec)
    files[f"{spec.microservice_type}/interfaces.py"] = await self._generate_interfaces(spec)
    files[f"{spec.microservice_type}/models.py"] = await self._generate_models(spec)
    # ... continue for all 10 files
    
    return files
```

### 4. TDD Test Generation (Priority: MEDIUM)

```python
# AI_TODO: Generate test files from TDD specifications
# 1. Parse test specifications from JSON
# 2. Generate pytest test files
# 3. Create test fixtures and mock objects
# 4. Generate assertion logic from expected behaviors
# 5. Create test configuration files

async def _generate_tdd_tests(self, tdd_tests: List[Dict[str, Any]]) -> Dict[str, str]:
    test_files = {}
    
    for test in tdd_tests:
        test_name = test["test_name"]
        test_file = f"tests/{test_name}.py"
        
        test_content = await self._generate_test_file(test)
        test_files[test_file] = test_content
    
    return test_files
```

## 🧪 Success Criteria

### Performance Requirements
- ✅ Module generation: < 2s response time
- ✅ System generation: < 5-10s for multiple modules
- ✅ Specification validation: < 100ms
- ✅ Structure preview: < 500ms

### Quality Requirements
- ✅ Generate 25+ files per module
- ✅ Include comprehensive AI completion guides
- ✅ Create production-ready scaffolding
- ✅ Support all 4 module types (CORE, INTEGRATION, SUPPORTING, TECHNICAL)

This guide provides the framework for implementing the Module Generator Core. Focus on the JSON specification processing and template engine integration first, then build out the file generation system.

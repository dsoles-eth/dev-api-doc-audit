import pytest
from unittest.mock import patch, MagicMock, Mock
from parameter_auditor import check_naming_convention, check_type_definitions, fetch_endpoint_data, run_audit
import json

# Fixtures

@pytest.fixture
def valid_endpoints():
    return [
        {
            "name": "get_user",
            "method": "GET",
            "params": [{"name": "user_id", "type": "int"}]
        },
        {
            "name": "create_user",
            "method": "POST",
            "params": [
                {"name": "user_name", "type": "str"},
                {"name": "email_address", "type": "str"}
            ]
        }
    ]

@pytest.fixture
def mixed_naming_endpoints():
    return [
        {
            "name": "get_user",
            "method": "GET",
            "params": [{"name": "user_id", "type": "int"}]
        },
        {
            "name": "create_user",
            "method": "POST",
            "params": [
                {"name": "userName", "type": "str"},
                {"name": "emailAddress", "type": "str"}
            ]
        }
    ]

@pytest.fixture
def type_mismatch_endpoints():
    return [
        {
            "name": "get_user",
            "method": "GET",
            "params": [{"name": "user_id", "type": "string"}]
        }
    ]

@pytest.fixture
def endpoint_schema():
    return {
        "user_id": "int",
        "user_name": "str",
        "email_address": "str"
    }

@pytest.fixture
def mock_response():
    mock = MagicMock()
    mock.status_code = 200
    mock.json.return_value = {"data": "success"}
    return mock

# Tests for check_naming_convention

class TestCheckNamingConvention:
    
    def test_check_naming_convention_snake_case_valid(self, valid_endpoints):
        """Test happy path with snake_case naming convention."""
        results = check_naming_convention(valid_endpoints, pattern="snake_case")
        assert isinstance(results, list)
        assert all(result.get("status") == "PASS" for result in results), "All params should pass snake_case check"
        
    def test_check_naming_convention_camel_case_violation(self, mixed_naming_endpoints):
        """Test error case where naming convention is violated."""
        results = check_naming_convention(mixed_naming
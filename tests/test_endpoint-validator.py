import pytest
from unittest import mock
from endpoint_validator import (
    validate_endpoints,
    validate_documentation,
    fetch_api_specs,
    generate_report
)

# Fixtures for test data
@pytest.fixture
def valid_endpoint():
    return {
        "path": "/api/users",
        "method": "GET",
        "description": "Retrieve user list",
        "examples": [{"status": 200, "body": "[]"}]
    }

@pytest.fixture
def endpoint_missing_description():
    return {
        "path": "/api/users",
        "method": "GET",
        "description": None,
        "examples": []
    }

@pytest.fixture
def endpoint_missing_examples():
    return {
        "path": "/api/users",
        "method": "GET",
        "description": "Retrieve user list",
        "examples": None
    }

@pytest.fixture
def valid_endpoints_list(valid_endpoint):
    return [valid_endpoint, valid_endpoint]

# Test suite for validate_endpoints
class TestValidateEndpoints:
    def test_validate_endpoints_all_valid(self, valid_endpoints_list):
        result = validate_endpoints(valid_endpoints_list)
        assert result["status"] == "pass"
        assert result["count"] == 2

    def test_validate_endpoints_missing_description(self, valid_endpoint, endpoint_missing_description):
        endpoints = [valid_endpoint, endpoint_missing_description]
        result = validate_endpoints(endpoints)
        assert result["status"] == "fail"
        assert result["errors"] is not None
        assert len(result["errors"]) > 0

    def test_validate_endpoints_missing_examples(self, endpoint_missing_examples):
        result = validate_endpoints([endpoint_missing_examples])
        assert result["status"] == "fail"
        assert "examples" in str(result.get("errors", {}))

# Test suite for validate_documentation
class TestValidateDocumentation:
    @mock.patch('endpoint_validator.validate_documentation')
    def test_documentation_check_pass(self, mock_validate, valid_endpoint):
        result = validate_documentation(valid_endpoint)
        assert result is True

    def test_documentation_check_empty_desc(self, valid_endpoint):
        valid_endpoint['description'] = ""
        result = validate_documentation(valid_endpoint)
        assert result is False

    def test_documentation_check_empty_examples(self, endpoint_missing_examples):
        result = validate_documentation(endpoint_missing_examples)
        assert result is False

# Test suite for fetch_api_specs (External Call Mocking)
class TestFetchApiSpecs:
    @mock.patch('endpoint_validator.requests.get')
    def test_fetch_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = [{"path": "/test"}]
        specs = fetch_api_specs("http://example.com/specs")
        assert len(specs) == 1
        mock_get.assert_called_once()

    @mock.patch('endpoint_validator.requests.get')
    def test_fetch_network_error(self, mock_get):
        mock_get.side_effect = Exception("Network Timeout")
        with pytest.raises(Exception):
            fetch_api_specs("http://example.com/specs")

    @mock.patch('endpoint_validator.requests.get')
    def test_fetch_invalid_json(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = ValueError("Invalid JSON")
        with pytest.raises(ValueError):
            fetch_api_specs("http://example.com/specs")

# Test suite for generate_report
class TestGenerateReport:
    @mock.patch('endpoint_validator.open')
    def test_generate_report_json(self, mock_open, valid_endpoints_list):
        mock_file = mock_open.return_value.__enter__.return_value
        result = generate_report(valid_endpoints_list, "json")
        assert "json" in result
        mock_open.assert_called_once()

    @mock.patch('endpoint_validator.open')
    def test_generate_report_txt(self, mock_open, valid_endpoints_list):
        mock_file = mock_open.return_value.__enter__.return_value
        result = generate_report(valid_endpoints_list, "txt")
        assert "txt" in result

    def test_generate_report_empty_input(self):
        result = generate_report([], "json")
        assert "0 endpoints" in result or "status" in result

# End of Test File
import pytest
import sys
import json
from unittest.mock import patch, MagicMock, mock_open, call
from collections import namedtuple
import deprecation_checker

# Define fixtures for sample data
SampleEndpoint = namedtuple('SampleEndpoint', ['path', 'method', 'deprecated', 'new_version'])

@pytest.fixture
def sample_spec_with_deprecations():
    return {
        "version": "1.0",
        "endpoints": [
            {"path": "/users", "method": "GET", "deprecated": True, "replace": "/users/v2"},
            {"path": "/orders", "method": "POST", "deprecated": True, "replace": "/orders/v2"},
            {"path": "/items", "method": "GET", "deprecated": False, "replace": None}
        ]
    }

@pytest.fixture
def sample_spec_empty():
    return {
        "version": "1.0",
        "endpoints": []
    }

@pytest.fixture
def sample_spec_invalid():
    return {
        "version": "1.0",
        "endpoints": "invalid_string"
    }

@pytest.fixture
def mock_api_docs_client():
    mock_client = MagicMock()
    mock_client.fetch_doc_version.return_value = {
        "1.0": "1.0.0 stable",
        "2.0": "2.0.0 stable"
    }
    return mock_client

@pytest.fixture
def mock_os_module():
    return MagicMock(wraps=__import__('os'))

# Test cases for identify_deprecated_endpoints
class TestIdentifyDeprecatedEndpoints:
    @patch('deprecation_checker.validate_spec', return_value=True)
    def test_returns_deprecated_list_when_present(self, mock_validate, sample_spec_with_deprecations):
        result = deprecation_checker.identify_deprecated_endpoints(sample_spec_with_deprecations)
        assert len(result) == 2
        assert any(ep['path'] == '/users' for ep in result)

    @patch('deprecation_checker.validate_spec', return_value=True)
    def test_returns_empty_list_when_no_deprecations(self, mock_validate, sample_spec_empty):
        result = deprecation_checker.identify_deprecated_endpoints(sample_spec_empty)
        assert result == []

    @patch('deprecation_checker.validate_spec', side_effect=ValueError("Invalid Spec"))
    def test_raises_error_on_invalid_spec_structure(self, mock_validate, sample_spec_invalid):
        with pytest.raises(ValueError):
            deprecation_checker.identify_deprecated_endpoints(sample_spec_invalid)

# Test cases for generate_migration_path
class TestGenerateMigrationPath:
    @patch('deprecation_checker.resolve_version')
    def test_generates_path_when_endpoint_exists(self, mock_resolve, sample_spec_with_deprecations, mock_os_module):
        mock_resolve.return_value = "/users/v2"
        result = deprecation_checker.generate_migration_path("/users", sample_spec_with_deprecations, "2.0")
        assert "/users" in result
        assert "/users/v2" in result

    @patch('deprecation_checker.resolve_version')
    def test_returns_none_for_unknown_endpoint(self, mock_resolve, sample_spec_with_deprecations, mock_os_module):
        mock_resolve.return_value = None
        result = deprecation_checker.generate_migration_path("/unknown", sample_spec_with_deprecations, "2.0")
        assert result is None

    @patch('deprecation_checker.resolve_version')
    def test_handles_missing_replace_field_gracefully(self, mock_resolve, sample_spec_empty, mock_os_module):
        mock_resolve.return_value = "No replacement available"
        result = deprecation_checker.generate_migration_path("/test", sample_spec_empty, "2.0")
        assert isinstance(result, str)

# Test cases for generate_compliance_report
class TestGenerateComplianceReport:
    @patch('deprecation_checker.identify_deprecated_endpoints')
    @patch('deprecation_checker.generate_migration_path')
    @patch('deprecation_checker.fetch_external_status')
    def test_generates_report_with_stats(self, mock_fetch, mock_path, mock_identify, sample_spec_with_deprecations):
        mock_identify.return_value = [{"path": "/users"}]
        mock_path.return_value = "
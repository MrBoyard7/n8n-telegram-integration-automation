"""Tests for DocumentationParser."""

from pathlib import Path

import pytest

from integration_automation.doc_parser import DocumentationParser
from integration_automation.models import AuthType, HttpMethod


SAMPLE_DOC = """
# Telematics Provider API

## Authentication
All requests require an API Key passed in the `X-API-Key` header.
Alternatively, Bearer Token authentication is supported via `Authorization: Bearer <token>`.

## Endpoints

### Submit Position Data
POST /v1/tracking/positions
Send telematics payload with device position data.

### Get Device Status
GET /v1/devices/{deviceId}/status
Retrieve current device status.

### Update Device Config
PUT /v1/devices/{deviceId}/config
Update device configuration settings.
"""


@pytest.fixture
def parser() -> DocumentationParser:
    return DocumentationParser(content=SAMPLE_DOC, provider_name="TelematicsProvider")


class TestDocumentationParser:
    def test_extract_auth_requirements(self, parser: DocumentationParser) -> None:
        auth = parser.extract_auth_requirements()
        auth_types = {a.auth_type for a in auth}
        assert AuthType.API_KEY in auth_types
        assert AuthType.BEARER_TOKEN in auth_types

    def test_extract_endpoints(self, parser: DocumentationParser) -> None:
        endpoints = parser.extract_endpoints()
        assert len(endpoints) >= 3

        methods_paths = {(e.method, e.path) for e in endpoints}
        assert (HttpMethod.POST, "/v1/tracking/positions") in methods_paths
        assert (HttpMethod.GET, "/v1/devices/{deviceId}/status") in methods_paths

    def test_generate_credential_list(self, parser: DocumentationParser) -> None:
        credentials = parser.generate_credential_list()
        field_names = {c.field_name for c in credentials}
        assert "api_key" in field_names
        assert "bearer_token" in field_names

    def test_build_integration_schema(self, parser: DocumentationParser) -> None:
        schema = parser.build_integration_schema("fleet-tracker-v1")
        assert schema.project_name == "fleet-tracker-v1"
        assert schema.provider_name == "TelematicsProvider"
        assert len(schema.endpoints) >= 3
        assert len(schema.credentials) >= 2

    def test_from_file(self, tmp_path: Path) -> None:
        doc_file = tmp_path / "api-docs.md"
        doc_file.write_text(SAMPLE_DOC, encoding="utf-8")
        parser = DocumentationParser.from_file(doc_file)
        assert parser.provider_name == "api-docs"

    def test_to_json(self, parser: DocumentationParser) -> None:
        result = parser.to_json("test-project")
        assert "fleet-tracker-v1" not in result
        assert "test-project" in result
        assert "TelematicsProvider" in result

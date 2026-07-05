"""Tests for PayloadBuilder and DataTransmitter."""

import json
from unittest.mock import MagicMock, patch

import httpx
import pytest

from integration_automation.doc_parser import DocumentationParser
from integration_automation.models import IntegrationSchema
from integration_automation.payload_builder import DataTransmitter, PayloadBuilder
from integration_automation.schema_mapper import SchemaMapper

SAMPLE_DOC = """
POST /v1/tracking/positions
API Key authentication via X-API-Key header.
"""

SAMPLE_SOURCE = {
    "vehicle": {"trackingDeviceId": "DEV-99", "ignitionOn": False, "odometerKm": 1000},
    "position": {
        "latitude": 45.0,
        "longitude": -73.0,
        "recordedAt": "2026-07-05T10:00:00Z",
        "speedKmh": 0.0,
        "headingDegrees": 0.0,
        "altitudeMeters": 10.0,
    },
}


@pytest.fixture
def schema() -> IntegrationSchema:
    parser = DocumentationParser(content=SAMPLE_DOC, provider_name="Provider")
    base = parser.build_integration_schema("test-proj")
    return SchemaMapper().enrich_schema(base)


class TestPayloadBuilder:
    def test_build_from_source(self, schema: IntegrationSchema) -> None:
        builder = PayloadBuilder(schema)
        payload = builder.build_from_source(SAMPLE_SOURCE)
        assert payload["deviceId"] == "DEV-99"
        assert payload["lat"] == 45.0


class TestDataTransmitter:
    def test_get_primary_endpoint(self, schema: IntegrationSchema) -> None:
        transmitter = DataTransmitter(schema, "https://api.example.com")
        assert transmitter.get_primary_endpoint() == "/v1/tracking/positions"

    def test_transmit_success(self, schema: IntegrationSchema) -> None:
        transmitter = DataTransmitter(
            schema,
            "https://api.example.com",
            auth_headers={"X-API-Key": "test-key"},
        )

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "accepted"}
        mock_response.text = '{"status": "accepted"}'

        with patch("httpx.Client") as mock_client:
            mock_client.return_value.__enter__.return_value.post.return_value = mock_response
            result = transmitter.transmit(SAMPLE_SOURCE)

        assert result.success is True
        assert result.status_code == 200
        assert result.payload_sent["deviceId"] == "DEV-99"

    def test_transmit_server_error(self, schema: IntegrationSchema) -> None:
        transmitter = DataTransmitter(schema, "https://api.example.com")

        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.json.return_value = {"error": "Internal Server Error"}
        mock_response.text = '{"error": "Internal Server Error"}'

        with patch("httpx.Client") as mock_client:
            mock_client.return_value.__enter__.return_value.post.return_value = mock_response
            result = transmitter.transmit(SAMPLE_SOURCE)

        assert result.success is False
        assert "500" in result.connection_status

    def test_format_telegram_feedback(self, schema: IntegrationSchema) -> None:
        transmitter = DataTransmitter(schema, "https://api.example.com")
        from integration_automation.models import TransmissionResult

        result = TransmissionResult(
            success=True,
            status_code=200,
            connection_status="Success (200 OK)",
            payload_sent={"deviceId": "DEV-99", "lat": 45.0},
        )
        message = transmitter.format_telegram_feedback(result)
        assert "Success" in message
        assert "DEV-99" in message
        assert "json" in message

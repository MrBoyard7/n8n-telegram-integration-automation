"""Build and transmit payloads to external provider endpoints."""

from __future__ import annotations

import json
from typing import Any

import httpx

from integration_automation.models import IntegrationSchema, TransmissionResult
from integration_automation.schema_mapper import SchemaMapper


class PayloadBuilder:
    """Build JSON payloads from source platform data using integration schemas."""

    def __init__(self, schema: IntegrationSchema) -> None:
        self.schema = schema
        self.mapper = SchemaMapper()

    def build_from_source(self, source_data: dict[str, Any]) -> dict[str, Any]:
        """Map source platform data to the provider's expected payload format."""
        if self.schema.field_mappings:
            result: dict[str, Any] = {}
            for mapping in self.schema.field_mappings:
                value = SchemaMapper._get_nested_value(source_data, mapping.source_field)
                if value is not None:
                    result[mapping.target_field] = self.mapper.apply_transform(
                        value, mapping.transform
                    )
            return result

        return self.mapper.map_source_to_target(source_data)


class DataTransmitter:
    """Execute data transmission to external platform endpoints."""

    def __init__(
        self,
        schema: IntegrationSchema,
        provider_base_url: str,
        auth_headers: dict[str, str] | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.schema = schema
        self.provider_base_url = provider_base_url.rstrip("/")
        self.auth_headers = auth_headers or {}
        self.timeout = timeout
        self.payload_builder = PayloadBuilder(schema)

    def get_primary_endpoint(self) -> str | None:
        """Return the first POST endpoint from the schema, or the first endpoint."""
        post_endpoints = [e for e in self.schema.endpoints if e.method.value == "POST"]
        if post_endpoints:
            return post_endpoints[0].path
        if self.schema.endpoints:
            return self.schema.endpoints[0].path
        return None

    def transmit(self, source_data: dict[str, Any]) -> TransmissionResult:
        """Extract data, build payload, and send to the external provider."""
        payload = self.payload_builder.build_from_source(source_data)
        endpoint = self.get_primary_endpoint()

        if endpoint is None:
            return TransmissionResult(
                success=False,
                status_code=0,
                connection_status="Configuration Error",
                payload_sent=payload,
                error_details="No endpoint defined in integration schema.",
            )

        url = f"{self.provider_base_url}{endpoint}"

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    url,
                    json=payload,
                    headers={**self.auth_headers, "Content-Type": "application/json"},
                )

            response_body: dict[str, Any] | str
            try:
                response_body = response.json()
            except json.JSONDecodeError:
                response_body = response.text

            success = 200 <= response.status_code < 300
            status_label = self._status_label(response.status_code)

            return TransmissionResult(
                success=success,
                status_code=response.status_code,
                connection_status=status_label,
                payload_sent=payload,
                response_body=response_body,
                error_details=None if success else str(response_body),
            )

        except httpx.RequestError as exc:
            return TransmissionResult(
                success=False,
                status_code=0,
                connection_status="Connection Failed",
                payload_sent=payload,
                error_details=str(exc),
            )

    @staticmethod
    def _status_label(status_code: int) -> str:
        labels = {
            200: "Success (200 OK)",
            201: "Created (201 Created)",
            400: "Bad Request (400)",
            401: "Unauthorized (401)",
            403: "Forbidden (403)",
            404: "Not Found (404)",
            500: "Server Error (500)",
            502: "Bad Gateway (502)",
            503: "Service Unavailable (503)",
        }
        return labels.get(status_code, f"HTTP {status_code}")

    def format_telegram_feedback(self, result: TransmissionResult) -> str:
        """Format transmission result as a Telegram notification message."""
        status_emoji = "✅" if result.success else "❌"
        lines = [
            f"{status_emoji} *Integration Transmission Report*",
            "",
            f"*Connection Status:* {result.connection_status}",
            f"*HTTP Status Code:* {result.status_code}",
            "",
            "*Payload Verification:*",
            f"```json\n{json.dumps(result.payload_sent, indent=2)}\n```",
        ]

        if result.error_details:
            lines.extend(["", f"*Error Details:*\n{result.error_details}"])

        return "\n".join(lines)

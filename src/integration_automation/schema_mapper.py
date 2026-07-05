"""Dynamic data mapping between source platform and external provider APIs."""

from __future__ import annotations

from typing import Any

from integration_automation.models import FieldMapping, IntegrationSchema


class SchemaMapper:
    """Cross-reference provider requirements with the source platform API structure."""

    DEFAULT_SOURCE_FIELDS: dict[str, str] = {
        "device_id": "vehicle.trackingDeviceId",
        "latitude": "position.latitude",
        "longitude": "position.longitude",
        "timestamp": "position.recordedAt",
        "speed": "position.speedKmh",
        "heading": "position.headingDegrees",
        "altitude": "position.altitudeMeters",
        "ignition_status": "vehicle.ignitionOn",
        "odometer": "vehicle.odometerKm",
    }

    DEFAULT_TARGET_FIELDS: dict[str, str] = {
        "device_id": "deviceId",
        "latitude": "lat",
        "longitude": "lng",
        "timestamp": "timestamp",
        "speed": "speed",
        "heading": "bearing",
        "altitude": "altitude",
        "ignition_status": "ignition",
        "odometer": "odometer",
    }

    TRANSFORMS: dict[str, str] = {
        "timestamp": "iso8601",
        "speed": "round_2",
        "heading": "round_0",
    }

    def __init__(
        self,
        source_fields: dict[str, str] | None = None,
        target_fields: dict[str, str] | None = None,
    ) -> None:
        self.source_fields = source_fields or self.DEFAULT_SOURCE_FIELDS
        self.target_fields = target_fields or self.DEFAULT_TARGET_FIELDS

    def generate_mappings(self) -> list[FieldMapping]:
        """Build field mappings between source and target API structures."""
        mappings: list[FieldMapping] = []

        for key, source_field in self.source_fields.items():
            target_field = self.target_fields.get(key)
            if target_field is None:
                continue

            mappings.append(
                FieldMapping(
                    source_field=source_field,
                    target_field=target_field,
                    transform=self.TRANSFORMS.get(key),
                )
            )

        return mappings

    def apply_transform(self, value: Any, transform: str | None) -> Any:
        """Apply a named transform to a field value."""
        if transform is None or value is None:
            return value

        if transform == "iso8601":
            return str(value)
        if transform == "round_2":
            return round(float(value), 2)
        if transform == "round_0":
            return round(float(value))

        return value

    def map_source_to_target(self, source_data: dict[str, Any]) -> dict[str, Any]:
        """Map a nested source payload to the flat target provider format."""
        mappings = self.generate_mappings()
        result: dict[str, Any] = {}

        for mapping in mappings:
            value = self._get_nested_value(source_data, mapping.source_field)
            if value is not None:
                result[mapping.target_field] = self.apply_transform(value, mapping.transform)
            elif mapping.default_value is not None:
                result[mapping.target_field] = mapping.default_value

        return result

    def build_payload_template(self) -> dict[str, Any]:
        """Generate a JSON payload template for n8n HTTP Request nodes."""
        mappings = self.generate_mappings()
        template: dict[str, Any] = {}

        for mapping in mappings:
            placeholder = f"{{{{ $json.{mapping.source_field.replace('.', '_')} }}}}"
            template[mapping.target_field] = placeholder

        return template

    def enrich_schema(self, schema: IntegrationSchema) -> IntegrationSchema:
        """Add field mappings and payload template to an integration schema."""
        schema.field_mappings = self.generate_mappings()
        schema.payload_template = self.build_payload_template()
        return schema

    @staticmethod
    def _get_nested_value(data: dict[str, Any], path: str) -> Any:
        """Retrieve a value from a nested dict using dot notation."""
        keys = path.split(".")
        current: Any = data

        for key in keys:
            if not isinstance(current, dict) or key not in current:
                return None
            current = current[key]

        return current

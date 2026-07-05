"""Tests for SchemaMapper."""

import pytest

from integration_automation.schema_mapper import SchemaMapper

SAMPLE_SOURCE_DATA = {
    "vehicle": {
        "trackingDeviceId": "DEV-001",
        "ignitionOn": True,
        "odometerKm": 45230.5,
    },
    "position": {
        "latitude": 48.8566,
        "longitude": 2.3522,
        "recordedAt": "2026-07-05T12:00:00Z",
        "speedKmh": 65.3,
        "headingDegrees": 180.0,
        "altitudeMeters": 35.0,
    },
}


class TestSchemaMapper:
    def test_generate_mappings(self) -> None:
        mapper = SchemaMapper()
        mappings = mapper.generate_mappings()
        assert len(mappings) >= 5

        source_fields = {m.source_field for m in mappings}
        assert "position.latitude" in source_fields

    def test_map_source_to_target(self) -> None:
        mapper = SchemaMapper()
        result = mapper.map_source_to_target(SAMPLE_SOURCE_DATA)

        assert result["deviceId"] == "DEV-001"
        assert result["lat"] == 48.8566
        assert result["lng"] == 2.3522
        assert result["speed"] == 65.3
        assert result["bearing"] == 180

    def test_apply_transform_round(self) -> None:
        mapper = SchemaMapper()
        assert mapper.apply_transform(65.789, "round_2") == 65.79

    def test_build_payload_template(self) -> None:
        mapper = SchemaMapper()
        template = mapper.build_payload_template()
        assert "deviceId" in template
        assert "{{" in template["deviceId"]

    def test_get_nested_value_missing(self) -> None:
        result = SchemaMapper._get_nested_value({"a": {"b": 1}}, "a.c")
        assert result is None

    def test_enrich_schema(self) -> None:
        from integration_automation.doc_parser import DocumentationParser

        parser = DocumentationParser(
            content="POST /v1/data\nAPI Key required", provider_name="Test"
        )
        schema = parser.build_integration_schema("proj")
        enriched = SchemaMapper().enrich_schema(schema)

        assert len(enriched.field_mappings) > 0
        assert len(enriched.payload_template) > 0

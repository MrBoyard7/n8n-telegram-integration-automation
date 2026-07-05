"""Tests for Pydantic models."""

from integration_automation.models import (
    AuthRequirement,
    AuthType,
    EndpointDefinition,
    HttpMethod,
    IntegrationSchema,
    TelegramCommand,
    TransmissionResult,
    ValidationResult,
)


class TestModels:
    def test_telegram_command(self) -> None:
        cmd = TelegramCommand(project_name="proj", user="user", password="pass")
        assert cmd.project_name == "proj"

    def test_validation_result_defaults(self) -> None:
        result = ValidationResult(valid=True, project_name="p", user="u")
        assert result.is_master_credential is False

    def test_integration_schema(self) -> None:
        schema = IntegrationSchema(
            project_name="test",
            provider_name="provider",
            auth_requirements=[
                AuthRequirement(name="key", auth_type=AuthType.API_KEY, header_name="X-API-Key")
            ],
            endpoints=[
                EndpointDefinition(path="/v1/data", method=HttpMethod.POST),
            ],
        )
        assert schema.project_name == "test"
        assert len(schema.auth_requirements) == 1

    def test_transmission_result(self) -> None:
        result = TransmissionResult(
            success=False,
            status_code=400,
            connection_status="Bad Request (400)",
            payload_sent={"key": "value"},
            error_details="Invalid payload",
        )
        assert result.success is False

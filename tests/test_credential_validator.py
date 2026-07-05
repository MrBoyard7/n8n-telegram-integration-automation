"""Tests for CredentialValidator."""

import pytest

from integration_automation.credential_validator import CredentialValidator
from integration_automation.models import TelegramCommand


@pytest.fixture
def validator() -> CredentialValidator:
    return CredentialValidator(management_api_url="http://localhost:8080")


class TestCredentialValidator:
    def test_blocks_master_credentials(self, validator: CredentialValidator) -> None:
        command = TelegramCommand(
            project_name="fleet-v1",
            user="admin",
            password="secret123",
        )
        result = validator.validate_local_only(command)
        assert result.valid is False
        assert result.is_master_credential is True

    def test_blocks_root_user(self, validator: CredentialValidator) -> None:
        command = TelegramCommand(
            project_name="fleet-v1",
            user="root",
            password="pass",
        )
        result = validator.validate_local_only(command)
        assert result.valid is False
        assert result.is_master_credential is True

    def test_valid_integration_credentials(self, validator: CredentialValidator) -> None:
        command = TelegramCommand(
            project_name="fleet-tracker-v1",
            user="integration_fleet_bot",
            password="dedicated-key-abc123",
        )
        result = validator.validate_local_only(command)
        assert result.valid is True
        assert result.integration_id == "local-fleet-tracker-v1"

    def test_rejects_empty_project_name(self, validator: CredentialValidator) -> None:
        command = TelegramCommand(project_name="", user="bot_user", password="key")
        result = validator.validate_local_only(command)
        assert result.valid is False

    def test_rejects_empty_password(self, validator: CredentialValidator) -> None:
        command = TelegramCommand(project_name="proj", user="bot_user", password="")
        result = validator.validate_local_only(command)
        assert result.valid is False

    def test_is_master_credential_detection(self, validator: CredentialValidator) -> None:
        assert validator.is_master_credential("admin") is True
        assert validator.is_master_credential("superuser_bot") is True
        assert validator.is_master_credential("integration_client") is False

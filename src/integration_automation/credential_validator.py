"""Validate integration credentials against the management platform."""

from __future__ import annotations

from typing import Any

import httpx

from integration_automation.models import TelegramCommand, ValidationResult


class CredentialValidator:
    """
    Validate Telegram-provided credentials against the platform management system.

    Security requirement: integration-dedicated credentials only.
    Master credentials are blocked to prevent unauthorized full-platform access.
    """

    MASTER_CREDENTIAL_PATTERNS: list[str] = [
        "admin",
        "root",
        "master",
        "superuser",
        "system",
    ]

    def __init__(
        self,
        management_api_url: str,
        timeout: float = 30.0,
    ) -> None:
        self.management_api_url = management_api_url.rstrip("/")
        self.timeout = timeout

    def is_master_credential(self, user: str) -> bool:
        """Detect if the provided user appears to be a master credential."""
        user_lower = user.lower().strip()
        return any(pattern in user_lower for pattern in self.MASTER_CREDENTIAL_PATTERNS)

    def validate(self, command: TelegramCommand) -> ValidationResult:
        """
        Validate credentials locally and against the management API.

        Returns a ValidationResult indicating whether access is granted.
        """
        if self.is_master_credential(command.user):
            return ValidationResult(
                valid=False,
                project_name=command.project_name,
                user=command.user,
                is_master_credential=True,
                error_message=(
                    "Access denied: master credentials are not allowed. "
                    "Please use integration-dedicated credentials."
                ),
            )

        if not command.project_name.strip():
            return ValidationResult(
                valid=False,
                project_name=command.project_name,
                user=command.user,
                error_message="Project Name is required and cannot be empty.",
            )

        if not command.user.strip() or not command.password.strip():
            return ValidationResult(
                valid=False,
                project_name=command.project_name,
                user=command.user,
                error_message="User and Password (Key) are required.",
            )

        return self._validate_via_api(command)

    def _validate_via_api(self, command: TelegramCommand) -> ValidationResult:
        """Call the management platform API to validate credentials."""
        payload = {
            "project_name": command.project_name,
            "user": command.user,
            "password": command.password,
            "credential_type": "integration",
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    f"{self.management_api_url}/api/v1/integrations/validate",
                    json=payload,
                )

            if response.status_code == 200:
                data: dict[str, Any] = response.json()
                return ValidationResult(
                    valid=True,
                    project_name=command.project_name,
                    user=command.user,
                    integration_id=data.get("integration_id"),
                )

            if response.status_code == 403:
                return ValidationResult(
                    valid=False,
                    project_name=command.project_name,
                    user=command.user,
                    is_master_credential=True,
                    error_message="Access denied: credential type not permitted for this integration.",
                )

            error_data = response.json() if response.content else {}
            return ValidationResult(
                valid=False,
                project_name=command.project_name,
                user=command.user,
                error_message=error_data.get(
                    "message", f"Validation failed (HTTP {response.status_code})"
                ),
            )

        except httpx.RequestError as exc:
            return ValidationResult(
                valid=False,
                project_name=command.project_name,
                user=command.user,
                error_message=f"Management API unreachable: {exc}",
            )

    def validate_local_only(self, command: TelegramCommand) -> ValidationResult:
        """
        Perform local validation without calling the management API.

        Useful for testing and offline development.
        """
        if self.is_master_credential(command.user):
            return ValidationResult(
                valid=False,
                project_name=command.project_name,
                user=command.user,
                is_master_credential=True,
                error_message="Access denied: master credentials are not allowed.",
            )

        if not all([command.project_name.strip(), command.user.strip(), command.password.strip()]):
            return ValidationResult(
                valid=False,
                project_name=command.project_name,
                user=command.user,
                error_message="Project Name, User, and Password are all required.",
            )

        return ValidationResult(
            valid=True,
            project_name=command.project_name,
            user=command.user,
            integration_id=f"local-{command.project_name}",
        )

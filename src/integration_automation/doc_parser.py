"""Parse and analyze third-party API documentation."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from integration_automation.models import (
    AuthRequirement,
    AuthType,
    CredentialField,
    EndpointDefinition,
    HttpMethod,
    IntegrationSchema,
)


class DocumentationParser:
    """Extract authentication requirements and endpoints from API documentation."""

    AUTH_PATTERNS: dict[AuthType, list[str]] = {
        AuthType.API_KEY: [
            r"api[_\s-]?key",
            r"x-api-key",
            r"apikey",
        ],
        AuthType.BEARER_TOKEN: [
            r"bearer\s+token",
            r"authorization:\s*bearer",
            r"jwt",
        ],
        AuthType.BASIC_AUTH: [
            r"basic\s+auth",
            r"username.*password",
        ],
        AuthType.OAUTH2: [
            r"oauth\s*2",
            r"client_id.*client_secret",
            r"access_token",
        ],
        AuthType.CUSTOM_HEADER: [
            r"custom\s+header",
            r"x-auth-token",
        ],
    }

    ENDPOINT_PATTERN = re.compile(
        r"(GET|POST|PUT|PATCH|DELETE)\s+(/[\w\-/{}\.:]+)",
        re.IGNORECASE,
    )

    def __init__(self, content: str, provider_name: str = "unknown") -> None:
        self.content = content
        self.provider_name = provider_name

    @classmethod
    def from_file(cls, path: Path, provider_name: str | None = None) -> DocumentationParser:
        """Load documentation from a file (Markdown, JSON, or plain text)."""
        content = path.read_text(encoding="utf-8")
        name = provider_name or path.stem
        return cls(content=content, provider_name=name)

    def extract_auth_requirements(self) -> list[AuthRequirement]:
        """Extract authentication requirements from documentation text."""
        requirements: list[AuthRequirement] = []
        content_lower = self.content.lower()

        for auth_type, patterns in self.AUTH_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, content_lower):
                    header_name = self._resolve_header_name(auth_type)
                    requirements.append(
                        AuthRequirement(
                            name=f"{auth_type.value}_auth",
                            auth_type=auth_type,
                            header_name=header_name,
                            description=f"Detected {auth_type.value} authentication",
                        )
                    )
                    break

        return self._deduplicate_auth(requirements)

    def extract_endpoints(self) -> list[EndpointDefinition]:
        """Extract API endpoints from documentation text."""
        endpoints: list[EndpointDefinition] = []
        seen: set[tuple[str, str]] = set()

        for match in self.ENDPOINT_PATTERN.finditer(self.content):
            method = match.group(1).upper()
            path = match.group(2)
            key = (method, path)
            if key in seen:
                continue
            seen.add(key)

            endpoints.append(
                EndpointDefinition(
                    path=path,
                    method=HttpMethod(method),
                    description=f"{method} {path}",
                )
            )

        return endpoints

    def generate_credential_list(
        self, auth_requirements: list[AuthRequirement] | None = None
    ) -> list[CredentialField]:
        """Generate the list of credentials to request from the client or provider."""
        auth_reqs = auth_requirements or self.extract_auth_requirements()
        credentials: list[CredentialField] = []

        for auth in auth_reqs:
            if auth.auth_type == AuthType.API_KEY:
                credentials.append(
                    CredentialField(
                        field_name="api_key",
                        label="API Key",
                        sensitive=True,
                        description="Provider API key for authentication",
                    )
                )
            elif auth.auth_type == AuthType.BEARER_TOKEN:
                credentials.append(
                    CredentialField(
                        field_name="bearer_token",
                        label="Bearer Token",
                        sensitive=True,
                        description="Bearer token for API authorization",
                    )
                )
            elif auth.auth_type == AuthType.BASIC_AUTH:
                credentials.extend(
                    [
                        CredentialField(
                            field_name="username",
                            label="Username",
                            sensitive=False,
                        ),
                        CredentialField(
                            field_name="password",
                            label="Password",
                            sensitive=True,
                        ),
                    ]
                )
            elif auth.auth_type == AuthType.OAUTH2:
                credentials.extend(
                    [
                        CredentialField(
                            field_name="client_id",
                            label="OAuth Client ID",
                            sensitive=False,
                        ),
                        CredentialField(
                            field_name="client_secret",
                            label="OAuth Client Secret",
                            sensitive=True,
                        ),
                    ]
                )

        return credentials

    def build_integration_schema(self, project_name: str) -> IntegrationSchema:
        """Build the complete Phase 1 integration schema."""
        auth_requirements = self.extract_auth_requirements()
        endpoints = self.extract_endpoints()
        credentials = self.generate_credential_list(auth_requirements)

        return IntegrationSchema(
            project_name=project_name,
            provider_name=self.provider_name,
            auth_requirements=auth_requirements,
            endpoints=endpoints,
            credentials=credentials,
        )

    def to_json(self, project_name: str) -> str:
        """Serialize the integration schema to JSON for n8n consumption."""
        schema = self.build_integration_schema(project_name)
        return json.dumps(schema.model_dump(), indent=2)

    @staticmethod
    def _resolve_header_name(auth_type: AuthType) -> str | None:
        mapping = {
            AuthType.API_KEY: "X-API-Key",
            AuthType.BEARER_TOKEN: "Authorization",
            AuthType.BASIC_AUTH: "Authorization",
            AuthType.OAUTH2: "Authorization",
            AuthType.CUSTOM_HEADER: "X-Auth-Token",
        }
        return mapping.get(auth_type)

    @staticmethod
    def _deduplicate_auth(requirements: list[AuthRequirement]) -> list[AuthRequirement]:
        seen: set[AuthType] = set()
        unique: list[AuthRequirement] = []
        for req in requirements:
            if req.auth_type not in seen:
                seen.add(req.auth_type)
                unique.append(req)
        return unique

"""Pydantic models for integration automation."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class AuthType(str, Enum):
    """Supported authentication methods extracted from API documentation."""

    API_KEY = "api_key"
    BEARER_TOKEN = "bearer_token"
    BASIC_AUTH = "basic_auth"
    OAUTH2 = "oauth2"
    CUSTOM_HEADER = "custom_header"


class HttpMethod(str, Enum):
    """HTTP methods supported by extracted endpoints."""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class AuthRequirement(BaseModel):
    """Authentication requirement extracted from provider documentation."""

    name: str
    auth_type: AuthType
    header_name: str | None = None
    description: str = ""
    required: bool = True


class EndpointDefinition(BaseModel):
    """API endpoint definition extracted from documentation."""

    path: str
    method: HttpMethod
    description: str = ""
    request_body_schema: dict[str, Any] | None = None
    response_schema: dict[str, Any] | None = None
    auth_required: bool = True


class CredentialField(BaseModel):
    """Credential field that must be requested from the client or provider."""

    field_name: str
    label: str
    field_type: str = "string"
    sensitive: bool = True
    description: str = ""


class FieldMapping(BaseModel):
    """Mapping between source platform field and target provider field."""

    source_field: str
    target_field: str
    transform: str | None = None
    default_value: Any = None


class IntegrationSchema(BaseModel):
    """Complete integration structure generated in Phase 1."""

    project_name: str
    provider_name: str
    auth_requirements: list[AuthRequirement] = Field(default_factory=list)
    endpoints: list[EndpointDefinition] = Field(default_factory=list)
    credentials: list[CredentialField] = Field(default_factory=list)
    field_mappings: list[FieldMapping] = Field(default_factory=list)
    payload_template: dict[str, Any] = Field(default_factory=dict)


class TelegramCommand(BaseModel):
    """Structured Telegram message parameters captured by the n8n trigger."""

    project_name: str
    user: str
    password: str


class ValidationResult(BaseModel):
    """Result of credential validation against the management platform."""

    valid: bool
    project_name: str
    user: str
    is_master_credential: bool = False
    error_message: str | None = None
    integration_id: str | None = None


class TransmissionResult(BaseModel):
    """Result of data transmission to the external platform."""

    success: bool
    status_code: int
    connection_status: str
    payload_sent: dict[str, Any]
    response_body: dict[str, Any] | str | None = None
    error_details: str | None = None

"""Mock management and analysis API for local development and testing."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from integration_automation.doc_parser import DocumentationParser
from integration_automation.schema_mapper import SchemaMapper

app = FastAPI(
    title="Integration Management API",
    description="Mock API for credential validation and schema management",
    version="1.0.0",
)

STORED_SCHEMAS: dict[str, dict] = {}

MASTER_USERS = {"admin", "root", "master", "superuser", "system"}


class ValidateRequest(BaseModel):
    project_name: str
    user: str
    password: str
    credential_type: str = "integration"


class AnalyzeRequest(BaseModel):
    project_name: str
    provider_name: str = "unknown"
    documentation: str


class SchemaStoreRequest(BaseModel):
    project_name: str
    provider_name: str
    auth_requirements: list = []
    endpoints: list = []
    credentials: list = []
    field_mappings: list = []
    payload_template: dict = {}


@app.post("/api/v1/integrations/validate")
def validate_credentials(request: ValidateRequest) -> dict:
    """Validate integration credentials against the management system."""
    if request.user.lower() in MASTER_USERS:
        raise HTTPException(
            status_code=403,
            detail={"message": "Master credentials are not allowed for integrations."},
        )

    if not all([request.project_name, request.user, request.password]):
        raise HTTPException(status_code=400, detail={"message": "All fields are required."})

    if request.project_name not in STORED_SCHEMAS and request.password != "valid-key":
        raise HTTPException(status_code=401, detail={"message": "Invalid credentials or project name."})

    return {
        "status": "valid",
        "integration_id": f"int-{request.project_name}",
        "project_name": request.project_name,
    }


@app.post("/api/v1/analyze")
def analyze_documentation(request: AnalyzeRequest) -> dict:
    """Analyze API documentation and return integration schema."""
    parser = DocumentationParser(request.documentation, request.provider_name)
    schema = parser.build_integration_schema(request.project_name)
    enriched = SchemaMapper().enrich_schema(schema)
    return enriched.model_dump()


@app.post("/api/v1/integrations/schemas")
def store_schema(request: SchemaStoreRequest) -> dict:
    """Store an integration schema."""
    data = request.model_dump()
    STORED_SCHEMAS[request.project_name] = data
    return {"status": "stored", "project_name": request.project_name}


@app.get("/api/v1/integrations/schemas/{project_name}")
def get_schema(project_name: str) -> dict:
    """Retrieve a stored integration schema."""
    if project_name not in STORED_SCHEMAS:
        sample_path = (
            Path(__file__).parent.parent
            / "config"
            / "sample-api-docs"
            / "telematics-provider.md"
        )
        if sample_path.exists():
            parser = DocumentationParser.from_file(sample_path, "TelematicsProvider")
            schema = parser.build_integration_schema(project_name)
            enriched = SchemaMapper().enrich_schema(schema)
            return enriched.model_dump()

        raise HTTPException(status_code=404, detail={"message": f"Schema not found: {project_name}"})

    return STORED_SCHEMAS[project_name]


@app.get("/api/v1/telematics/latest")
def get_latest_telematics(project: str = "default") -> dict:
    """Return sample telematics data from the source platform."""
    return {
        "vehicle": {
            "trackingDeviceId": f"DEV-{project.upper()}",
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


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

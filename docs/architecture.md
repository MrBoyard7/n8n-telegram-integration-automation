# Architecture

## System Overview

The n8n Telegram Integration Automation system is designed as a modular, two-phase pipeline that separates integration setup (Phase 1) from client-facing execution (Phase 2).

## Phase 1: Analysis and Structuring

### Documentation Processing

The `DocumentationParser` class (`src/integration_automation/doc_parser.py`) receives technical documentation and:

1. Scans for authentication patterns (API Key, Bearer Token, Basic Auth, OAuth2)
2. Extracts HTTP endpoints using regex pattern matching
3. Generates a credential request list for the client/provider

### Dynamic Data Mapping

The `SchemaMapper` class (`src/integration_automation/schema_mapper.py`) cross-references provider field requirements with the source platform's API structure:

- Maps nested source fields (e.g., `position.latitude`) to flat target fields (e.g., `lat`)
- Applies transforms (ISO 8601 timestamps, rounding)
- Generates n8n-compatible payload templates with expression placeholders

### n8n Workflow

The Phase 1 workflow (`n8n/workflows/phase1-doc-analysis.json`) exposes a webhook endpoint that:

1. Receives documentation content via POST
2. Calls the analysis service
3. Stores the generated schema in the management platform
4. Returns the complete integration schema

## Phase 2: Execution via Telegram

### Command Interface

The Telegram Trigger node captures structured messages with three parameters:

| Parameter | Description |
|-----------|-------------|
| Project Name | Unique identifier for the integration |
| User | Integration-dedicated username |
| Password | Integration authentication key |

### Validation and Security

The `CredentialValidator` (`src/integration_automation/credential_validator.py`) enforces:

- Master credential detection and blocking
- Required field validation
- Remote validation against the management API

### Data Transmission

Once authenticated, the workflow:

1. Fetches latest data from the source platform API
2. Loads the integration schema for the project
3. Maps source data to the provider's expected format
4. Sends the payload via HTTP POST to the external endpoint

### Monitoring and Feedback

The `DataTransmitter` evaluates the provider's response and formats a Telegram message containing:

- Connection status (200 OK, 400 Bad Request, 500 Server Error, etc.)
- Full JSON payload dump for client audit

## Component Diagram

```mermaid
graph TB
    subgraph "Phase 1 - Setup"
        DOC[API Documentation] --> PARSER[DocumentationParser]
        PARSER --> AUTH[Auth Extractor]
        PARSER --> EP[Endpoint Extractor]
        AUTH --> SCHEMA[Integration Schema]
        EP --> SCHEMA
        MAPPER[SchemaMapper] --> SCHEMA
    end

    subgraph "Phase 2 - Execution"
        TG[Telegram Bot] --> TRIGGER[Telegram Trigger]
        TRIGGER --> PARSE[Parse Message]
        PARSE --> MASTER{Master Creds?}
        MASTER -->|Yes| BLOCK[Block & Notify]
        MASTER -->|No| VALIDATE[Validate Credentials]
        VALIDATE -->|Invalid| FAIL[Notify Error]
        VALIDATE -->|Valid| FETCH[Fetch Source Data]
        FETCH --> MAP[Map Payload]
        MAP --> SEND[Send to Provider]
        SEND --> FEEDBACK[Telegram Feedback]
    end

    SCHEMA --> VALIDATE
```

## Technology Stack

| Component | Technology |
|-----------|------------|
| Workflow Engine | n8n |
| Client Interface | Telegram Bot API |
| Analysis Engine | Python 3.9+ |
| Data Validation | Pydantic v2 |
| HTTP Client | httpx |
| CI/CD | GitHub Actions |
| Code Coverage | Codecov |
| Code Formatting | Black + Ruff |

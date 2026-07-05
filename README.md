# n8n Telegram Integration Automation

[![CI](https://github.com/MrBoyard7/n8n-telegram-integration-automation/actions/workflows/ci.yml/badge.svg)](https://github.com/MrBoyard7/n8n-telegram-integration-automation/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/MrBoyard7/n8n-telegram-integration-automation/branch/main/graph/badge.svg)](https://codecov.io/gh/MrBoyard7/n8n-telegram-integration-automation)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![n8n](https://img.shields.io/badge/n8n-workflow-FF6D5A.svg)](https://n8n.io/)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4.svg)](https://core.telegram.org/bots)

> AI-powered automated integration system built with **n8n** that analyzes third-party API documentation, generates connection structures, and enables clients to execute, authenticate, and monitor data transmission directly through a **Telegram bot**.

**Author:** Prince Boyard MBOUNGOU NGOMA ([@MrBoyard7](https://github.com/MrBoyard7))

---

## Overview

This project implements a two-phase automation pipeline:

| Phase | Description |
|-------|-------------|
| **Phase 1** | AI analyzes third-party API documentation, extracts authentication requirements and endpoints, and generates dynamic data mapping schemas |
| **Phase 2** | Clients interact via Telegram bot to authenticate, trigger data transmission, and receive real-time status feedback with payload verification |

## Architecture

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────────────┐
│  Telegram Bot   │────▶│   n8n Phase 2 │────▶│  Management API     │
│  (Client UI)    │◀────│   Workflow    │◀────│  (Auth Validation)  │
└─────────────────┘     └──────┬───────┘     └─────────────────────┘
                               │
                    ┌──────────┼──────────┐
                    ▼          ▼          ▼
            ┌───────────┐ ┌────────┐ ┌──────────────┐
            │ Source API│ │ Mapper │ │ Provider API │
            │ (Our Data)│ │ Engine │ │ (External)   │
            └───────────┘ └────────┘ └──────────────┘
```

## File Tree

```
g/
├── .github/
│   └── workflows/
│       └── ci.yml                          # GitHub Actions CI pipeline
├── config/
│   └── sample-api-docs/
│       └── telematics-provider.md          # Sample API documentation
├── docs/
│   ├── architecture.md                     # System architecture details
│   └── setup-guide.md                      # Step-by-step setup instructions
├── n8n/
│   └── workflows/
│       ├── phase1-doc-analysis.json        # Phase 1: Doc analysis workflow
│       └── phase2-telegram-execution.json  # Phase 2: Telegram execution workflow
├── scripts/
│   ├── mock_api_server.py                  # Local mock API for testing
│   └── validate-workflows.py               # n8n workflow JSON validator
├── src/
│   └── integration_automation/
│       ├── __init__.py
│       ├── cli.py                          # Command-line interface
│       ├── credential_validator.py         # Auth validation & master credential blocking
│       ├── doc_parser.py                   # API documentation parser
│       ├── models.py                       # Pydantic data models
│       ├── payload_builder.py              # Payload construction & transmission
│       └── schema_mapper.py                # Dynamic field mapping engine
├── tests/
│   ├── test_credential_validator.py
│   ├── test_doc_parser.py
│   ├── test_models.py
│   ├── test_payload_builder.py
│   └── test_schema_mapper.py
├── .codecov.yml
├── .env.example
├── .gitignore
├── LICENSE                                 # MIT License
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Quick Start

### Prerequisites

- Python 3.9+
- [n8n](https://n8n.io/) (self-hosted or cloud)
- A Telegram Bot token (from [@BotFather](https://t.me/BotFather))

### Installation

```bash
git clone https://github.com/MrBoyard7/n8n-telegram-integration-automation.git
cd n8n-telegram-integration-automation

python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

pip install -r requirements-dev.txt
pip install -e .
```

### Run Tests

```bash
pytest
```

### Analyze API Documentation (Phase 1)

```bash
python -m integration_automation.cli analyze config/sample-api-docs/telematics-provider.md \
  --project-name fleet-tracker-v1 \
  --output config/integration-schemas/fleet-tracker-v1.json
```

### Validate Credentials

```bash
python -m integration_automation.cli validate \
  --project-name fleet-tracker-v1 \
  --user integration_fleet_bot \
  --password dedicated-key-abc123
```

Or use the installed console scripts:

```bash
integration-analyze config/sample-api-docs/telematics-provider.md --project-name fleet-tracker-v1
integration-validate --project-name fleet-tracker-v1 --user integration_fleet_bot --password dedicated-key-abc123
```

### Start Mock API (Local Testing)

```bash
pip install fastapi uvicorn
uvicorn scripts.mock_api_server:app --host 0.0.0.0 --port 8090 --reload
```

### Import n8n Workflows

1. Open your n8n instance
2. Go to **Workflows** → **Import from File**
3. Import `n8n/workflows/phase1-doc-analysis.json`
4. Import `n8n/workflows/phase2-telegram-execution.json`
5. Configure credentials (Telegram Bot, HTTP Header Auth)
6. Set environment variables from `.env.example`

### Telegram Bot Usage

Send a structured message to your bot:

```
Project: fleet-tracker-v1
User: integration_fleet_bot
Password: dedicated-key-abc123
```

The bot responds with:
- Connection status (success or error details)
- Full JSON payload verification dump

## Security

- **Master credential blocking**: Users like `admin`, `root`, `master` are automatically rejected
- **Integration-dedicated credentials**: Only credentials scoped to a specific integration are accepted
- **Validation via Management API**: All credentials are verified against the platform before execution

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

Copyright (c) 2026 Prince Boyard MBOUNGOU NGOMA

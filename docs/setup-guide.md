# Setup Guide

## Step 1: Clone and Install

```bash
git clone https://github.com/MrBoyard7/n8n-telegram-integration-automation.git
cd n8n-telegram-integration-automation

python -m venv .venv

# Activate virtual environment
# Linux/macOS:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

pip install -r requirements-dev.txt
pip install -e .
```

## Step 2: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your actual values:

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Token from @BotFather |
| `MANAGEMENT_API_URL` | Your platform management API URL |
| `SOURCE_API_URL` | Your telematics/data platform API |
| `PROVIDER_API_URL` | External provider API base URL |
| `PROVIDER_API_KEY` | Provider authentication key |

## Step 3: Create Telegram Bot

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the prompts
3. Copy the bot token to your `.env` file
4. Optionally set a description: `/setdescription`

## Step 4: Set Up n8n

### Option A: Docker

```bash
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -e TELEGRAM_BOT_TOKEN=your-token \
  -e MANAGEMENT_API_URL=http://host.docker.internal:8090 \
  -e SOURCE_API_URL=http://host.docker.internal:8090 \
  -e PROVIDER_API_URL=https://provider-api.example.com \
  -v n8n_data:/home/node/.n8n \
  n8nio/n8n
```

### Option B: npm

```bash
npm install -g n8n
n8n start
```

## Step 5: Import Workflows

1. Navigate to `http://localhost:5678`
2. Click **Workflows** in the sidebar
3. Click **Add Workflow** → **Import from File**
4. Select `n8n/workflows/phase1-doc-analysis.json`
5. Repeat for `n8n/workflows/phase2-telegram-execution.json`
6. Configure Telegram credentials in each workflow
7. Activate both workflows

## Step 6: Run Phase 1 (Generate Integration Schema)

### Using CLI

```bash
integration-analyze config/sample-api-docs/telematics-provider.md \
  --project-name fleet-tracker-v1 \
  --provider-name TelematicsProvider \
  --output config/integration-schemas/fleet-tracker-v1.json
```

### Using n8n Webhook

```bash
curl -X POST http://localhost:5678/webhook/analyze-docs \
  -H "Content-Type: application/json" \
  -d '{
    "project_name": "fleet-tracker-v1",
    "provider_name": "TelematicsProvider",
    "documentation": "POST /v1/tracking/positions\nAPI Key via X-API-Key header"
  }'
```

## Step 7: Test Phase 2 (Telegram Execution)

### Start Mock API (for local testing)

```bash
pip install fastapi uvicorn
uvicorn scripts.mock_api_server:app --host 0.0.0.0 --port 8090 --reload
```

### Send Telegram Message

Open your bot in Telegram and send:

```
Project: fleet-tracker-v1
User: integration_fleet_bot
Password: valid-key
```

Expected response:

```
✅ Integration Transmission Report

Connection Status: Success (200 OK)
HTTP Status Code: 200

Payload Verification:
{
  "deviceId": "DEV-FLEET-TRACKER-V1",
  "lat": 48.8566,
  "lng": 2.3522,
  ...
}
```

### Test Master Credential Blocking

Send with `User: admin` — you should receive an access denied message.

## Step 8: Run Test Suite

```bash
# All tests
pytest

# With coverage report
pytest --cov=integration_automation --cov-report=html

# Validate n8n workflows
python scripts/validate-workflows.py

# Lint
ruff check src/ tests/
black --check src/ tests/
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Telegram bot not responding | Verify bot token and workflow is activated |
| 403 on validation | Check you're not using master credentials |
| Empty payload | Ensure integration schema exists for the project name |
| n8n webhook not reachable | Set `WEBHOOK_URL` for external access |

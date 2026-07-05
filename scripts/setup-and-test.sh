#!/usr/bin/env bash
# Setup, Test, and Package Script for Linux/macOS
# Run from the project root: bash scripts/setup-and-test.sh

set -euo pipefail
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_ROOT"

echo "=== n8n Telegram Integration Automation - Setup ==="
echo "Project: $PROJECT_ROOT"

# Git init
if [ ! -d .git ]; then
    git init
    echo "[OK] Git repository initialized"
else
    echo "[OK] Git repository already exists"
fi

# Virtual environment
if [ ! -d .venv ]; then
    python3 -m venv .venv
    echo "[OK] Virtual environment created"
fi
source .venv/bin/activate

# Install dependencies
pip install -r requirements-dev.txt -q
pip install -e . -q
echo "[OK] Dependencies installed"

# Run tests
echo ""
echo "=== Running Tests ==="
python -m pytest -v --cov=integration_automation --cov-report=term-missing

# Validate workflows
echo ""
echo "=== Validating n8n Workflows ==="
python scripts/validate-workflows.py

# Create ZIP
echo ""
echo "=== Creating ZIP Archive ==="
ZIP_PATH="$HOME/Downloads/n8n-telegram-integration-automation.zip"
rm -f "$ZIP_PATH"
zip -r "$ZIP_PATH" . \
    -x ".venv/*" "__pycache__/*" "*.pyc" ".git/*" ".pytest_cache/*" ".mypy_cache/*" "htmlcov/*"
echo "[OK] ZIP created: $ZIP_PATH ($(du -h "$ZIP_PATH" | cut -f1))"

echo ""
echo "=== Done! ==="

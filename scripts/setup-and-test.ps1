# Setup, Test, and Package Script for Windows
# Run from the project root: .\scripts\setup-and-test.ps1

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $ProjectRoot

Write-Host "=== n8n Telegram Integration Automation - Setup ===" -ForegroundColor Cyan
Write-Host "Project: $ProjectRoot"

# 1. Git init
if (-not (Test-Path ".git")) {
    git init
    Write-Host "[OK] Git repository initialized" -ForegroundColor Green
} else {
    Write-Host "[OK] Git repository already exists" -ForegroundColor Green
}

# 2. Virtual environment
if (-not (Test-Path ".venv")) {
    python -m venv .venv
    Write-Host "[OK] Virtual environment created" -ForegroundColor Green
}

& .\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements-dev.txt -q
pip install -e . -q
Write-Host "[OK] Dependencies installed" -ForegroundColor Green

# 4. Run tests
Write-Host "`n=== Running Tests ===" -ForegroundColor Cyan
python -m pytest -v --cov=integration_automation --cov-report=term-missing
$TestExit = $LASTEXITCODE

# 5. Validate workflows
Write-Host "`n=== Validating n8n Workflows ===" -ForegroundColor Cyan
python scripts/validate-workflows.py
$ValidateExit = $LASTEXITCODE

# 6. Create ZIP
Write-Host "`n=== Creating ZIP Archive ===" -ForegroundColor Cyan
$ZipPath = "$env:USERPROFILE\Downloads\n8n-telegram-integration-automation.zip"
if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }

$ExcludeDirs = @(".venv", "__pycache__", ".git", ".pytest_cache", ".mypy_cache", "htmlcov")
$Files = Get-ChildItem -Path $ProjectRoot -Recurse -File | Where-Object {
    $rel = $_.FullName.Substring($ProjectRoot.Length + 1)
    -not ($ExcludeDirs | Where-Object { $rel -like "$_*\\*" -or $rel -like "$_*" })
    -and $_.Extension -ne ".pyc"
}

Compress-Archive -Path ($Files | ForEach-Object { $_.FullName }) -DestinationPath $ZipPath -Force
$ZipSize = (Get-Item $ZipPath).Length / 1KB
Write-Host "[OK] ZIP created: $ZipPath ($([math]::Round($ZipSize, 1)) KB)" -ForegroundColor Green

# Summary
Write-Host "`n=== Summary ===" -ForegroundColor Cyan
if ($TestExit -eq 0) { Write-Host "Tests: PASSED" -ForegroundColor Green }
else { Write-Host "Tests: FAILED (exit $TestExit)" -ForegroundColor Red }

if ($ValidateExit -eq 0) { Write-Host "Workflows: VALID" -ForegroundColor Green }
else { Write-Host "Workflows: INVALID (exit $ValidateExit)" -ForegroundColor Red }

Write-Host "ZIP: $ZipPath"
Write-Host "`nDone!" -ForegroundColor Cyan

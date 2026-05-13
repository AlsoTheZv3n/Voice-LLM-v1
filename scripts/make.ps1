# Windows-Aequivalent zum Makefile (PowerShell).
# Aufruf: .\scripts\make.ps1 <target>

param([string]$Target = "help")

$ErrorActionPreference = "Stop"
$Py = ".\.venv\Scripts\python.exe"
$Pip = ".\.venv\Scripts\pip.exe"

function Help {
    Write-Host "Targets:"
    Write-Host "  install      Dependencies installieren"
    Write-Host "  test         Unit+Smoke Tests (ohne slow-Marker)"
    Write-Host "  test-slow    Slow/Integration Tests"
    Write-Host "  lint         ruff check"
    Write-Host "  format       ruff format"
    Write-Host "  typecheck    mypy"
    Write-Host "  coverage     Coverage HTML"
    Write-Host "  serve        uvicorn"
    Write-Host "  db-up        Docker DB starten"
    Write-Host "  db-down      Docker DB stoppen"
    Write-Host "  ingest       RAG re-ingest"
}

switch ($Target) {
    "help"      { Help }
    "install"   { & $Pip install -r requirements.txt; & $Pip install -r requirements-dev.txt }
    "test"      { & $Py -m pytest tests/unit/ tests/smoke/ -v --tb=short -m "not slow" }
    "test-slow" { & $Py -m pytest tests/ -v --tb=short -m "slow or integration" }
    "lint"      { & $Py -m ruff check . }
    "format"    { & $Py -m ruff format . }
    "typecheck" { & $Py -m mypy . --ignore-missing-imports --exclude training/ --exclude .venv/ }
    "check"     { & $Py -m ruff check .; & $Py -m mypy . --ignore-missing-imports --exclude training/ --exclude .venv/; & $Py -m pytest tests/unit/ tests/smoke/ -v --tb=short -m "not slow" }
    "coverage"  { & $Py -m pytest tests/unit/ tests/smoke/ --cov=stt --cov=tts --cov=llm --cov=tools --cov=rag --cov=pipeline --cov-report=html --cov-report=term-missing -m "not slow" }
    "serve"     { & $Py -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload }
    "db-up"     { docker compose -f docker/docker-compose.yml up -d db }
    "db-down"   { docker compose -f docker/docker-compose.yml down }
    "ingest"    { $env:PYTHONPATH = "."; & $Py rag/ingest.py --reset }
    default     { Write-Host "Unbekanntes Target: $Target"; Help; exit 1 }
}

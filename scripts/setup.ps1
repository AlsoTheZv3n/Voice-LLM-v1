# Phase 0.7 - Setup fuer Windows (PowerShell)
$ErrorActionPreference = "Stop"

Write-Host "==> Virtual Environment"
if (-not (Test-Path ".venv")) {
    # Python 3.11 bevorzugt, Fallback 3.12
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py -and (& py -3.11 --version 2>$null)) {
        py -3.11 -m venv .venv
    } else {
        python -m venv .venv
    }
}
& .\.venv\Scripts\Activate.ps1

Write-Host "==> Dependencies"
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

Write-Host "==> Environment"
if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    Write-Host "==> .env aus .env.example erstellt - bitte ggf. anpassen"
}

Write-Host "==> Docker DB"
docker compose -f docker/docker-compose.yml up -d db

Write-Host "==> Warte auf DB-Healthcheck"
for ($i = 0; $i -lt 20; $i++) {
    try {
        $status = docker inspect --format='{{.State.Health.Status}}' voice-it-db 2>$null
    } catch { $status = "starting" }
    if ($status -eq "healthy") {
        Write-Host "==> DB ready"
        break
    }
    Start-Sleep -Seconds 1
}

Write-Host "==> Done. Start mit: uvicorn main:app --reload"

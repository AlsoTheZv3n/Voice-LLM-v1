#!/bin/bash
# Phase 0.7 - Setup fuer Linux/Mac
set -e

echo "==> Virtual Environment"
python3.11 -m venv .venv
source .venv/bin/activate

echo "==> Dependencies"
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

echo "==> Environment"
if [ ! -f .env ]; then
    cp .env.example .env
    echo "==> .env aus .env.example erstellt - bitte ggf. anpassen"
fi

echo "==> Docker DB"
docker compose -f docker/docker-compose.yml up -d db

echo "==> Warte auf DB-Healthcheck"
for i in $(seq 1 20); do
    status=$(docker inspect --format='{{.State.Health.Status}}' voice-it-db 2>/dev/null || echo "starting")
    if [ "$status" = "healthy" ]; then
        echo "==> DB ready"
        break
    fi
    sleep 1
done

echo "==> Done. Start mit: uvicorn main:app --reload"

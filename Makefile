.PHONY: help install test test-fast test-slow lint format typecheck coverage clean serve db-up db-down ingest

help:
	@echo "make install     - Dependencies installieren"
	@echo "make test        - Unit + Smoke Tests (schnell, ohne slow-Marker)"
	@echo "make test-slow   - Slow / Integration Tests (mit LLM-Lade)"
	@echo "make lint        - ruff check"
	@echo "make format      - ruff format"
	@echo "make typecheck   - mypy"
	@echo "make coverage    - Coverage-Report (HTML)"
	@echo "make serve       - uvicorn auf 127.0.0.1:8001"
	@echo "make db-up       - Docker DB starten"
	@echo "make db-down     - Docker DB stoppen"
	@echo "make ingest      - RAG-Docs neu indexieren"

install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test:
	pytest tests/unit/ tests/smoke/ -v --tb=short -m "not slow"

test-slow:
	pytest tests/ -v --tb=short -m "slow or integration"

lint:
	ruff check .

format:
	ruff format .

typecheck:
	mypy . --ignore-missing-imports --exclude training/ --exclude .venv/

check: lint typecheck test

coverage:
	pytest tests/unit/ tests/smoke/ --cov=stt --cov=tts --cov=llm --cov=tools --cov=rag --cov=pipeline --cov-report=html --cov-report=term-missing -m "not slow"

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache .coverage htmlcov coverage.xml
	find . -type d -name __pycache__ -exec rm -rf {} +

serve:
	uvicorn main:app --host 127.0.0.1 --port 8001 --reload

db-up:
	docker compose -f docker/docker-compose.yml up -d db

db-down:
	docker compose -f docker/docker-compose.yml down

ingest:
	PYTHONPATH=. python rag/ingest.py --reset

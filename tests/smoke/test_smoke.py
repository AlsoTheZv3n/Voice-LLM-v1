"""Smoke Tests.

Phase 7.2: /health, /health/db, WS connect, static files served.

Achtung: TestClient(app) laedt main.py - und damit Whisper. Das ist langsam,
aber gewollt fuer den End-to-End Smoke-Test. Mit WHISPER_MODEL_SIZE=tiny in CI.
"""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_db_health_endpoint() -> None:
    res = client.get("/health/db")
    assert res.status_code == 200
    assert res.json()["db"] == "connected"


def test_websocket_connects() -> None:
    with client.websocket_connect("/ws") as ws:
        assert ws is not None


def test_static_files_served() -> None:
    res = client.get("/static/index.html")
    assert res.status_code == 200
    assert "Voice IT Agent" in res.text

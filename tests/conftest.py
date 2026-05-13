"""Globale pytest Fixtures.

Phase 7.1: test_db, silent_wav, mock_tool_map.
"""

import io

import numpy as np
import psycopg2
import pytest
import soundfile as sf

from config import settings


@pytest.fixture(scope="session")
def test_db():
    """Test-Datenbankverbindung (laeuft gegen die normale pgvector-DB)."""
    conn = psycopg2.connect(settings.database_url)
    yield conn
    conn.close()


@pytest.fixture
def silent_wav() -> bytes:
    """1 Sekunde Stille als WAV-Bytes."""
    samples = np.zeros(16000, dtype=np.float32)
    buf = io.BytesIO()
    sf.write(buf, samples, 16000, format="WAV")
    return buf.getvalue()


@pytest.fixture
def mock_tool_map() -> dict:
    """Stand-In Tool-Map fuer LLM-Tests ohne echte Tool-Ausfuehrung."""
    return {
        "get_system_info": lambda category: {"cpu": {"percent": 42}, "category": category},
        "run_shell": lambda command, timeout=10: {"stdout": "ok", "returncode": 0},
        "network_diagnose": lambda action, target, port=None: {"target": target, "ok": True},
        "manage_service": lambda service_name, action: {"service": service_name, "action": action},
        "search_knowledge_base": lambda query, top_k=3: {"query": query, "results": [], "found": 0},
    }

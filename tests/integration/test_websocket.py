"""WebSocket Integration Tests (Phase 7.3).

Lazy-import von main, damit der Smoke-Lauf nicht doppelt das Modell laedt -
TestClient(app) instanziiert die globale VoicePipeline in main.py.
"""

import io

import numpy as np
import pytest
import soundfile as sf
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _silent_wav(duration_s: float = 1.0, sample_rate: int = 16000) -> bytes:
    samples = np.zeros(int(duration_s * sample_rate), dtype=np.float32)
    buf = io.BytesIO()
    sf.write(buf, samples, sample_rate, format="WAV")
    return buf.getvalue()


@pytest.mark.integration
def test_websocket_reset_command() -> None:
    with client.websocket_connect("/ws") as ws:
        ws.send_text("__RESET__")
        response = ws.receive_text()
        assert response == "__RESET_OK__"


@pytest.mark.slow
@pytest.mark.integration
def test_websocket_silent_audio_no_crash() -> None:
    with client.websocket_connect("/ws") as ws:
        ws.send_bytes(_silent_wav())
        # Stille -> keine Antwort + kein __END__, einfach kein Crash
        ws.send_text("__RESET__")  # naechste sichtbare Nachricht
        assert ws.receive_text() == "__RESET_OK__"

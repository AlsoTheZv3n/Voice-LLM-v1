"""STT Unit Tests.

Phase 1.5: Whisper-Transkription Mock-WAV, leeres Audio, Rueckgabewerte.

Achtung: Das Whisper-Modell wird beim Test einmalig geladen (scope='module').
Mit WHISPER_MODEL_SIZE=tiny dauert das ~5-10s.
"""

import io

import numpy as np
import pytest
import soundfile as sf

from stt.whisper import WhisperSTT


@pytest.fixture(scope="module")
def stt() -> WhisperSTT:
    return WhisperSTT()


def make_wav_bytes(duration_s: float = 1.0, sample_rate: int = 16000) -> bytes:
    samples = np.zeros(int(duration_s * sample_rate), dtype=np.float32)
    buf = io.BytesIO()
    sf.write(buf, samples, sample_rate, format="WAV")
    return buf.getvalue()


def test_transcribe_silence_returns_empty_string(stt: WhisperSTT) -> None:
    """Stiller Input darf nicht crashen und sollte leeren String liefern."""
    audio = make_wav_bytes(duration_s=1.0)
    result = stt.transcribe(audio)
    assert isinstance(result, str)
    assert result == ""


def test_transcribe_empty_bytes_returns_empty(stt: WhisperSTT) -> None:
    """Komplett leere Bytes -> kein Crash, leerer String."""
    result = stt.transcribe(b"")
    assert result == ""


def test_transcribe_returns_string_type(stt: WhisperSTT) -> None:
    audio = make_wav_bytes(duration_s=0.5)
    result = stt.transcribe(audio)
    assert isinstance(result, str)

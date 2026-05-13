"""TTS Unit Tests.

Phase 2.4: WAV-Bytes-Output, WAV-Header (RIFF), Satz-Splitting, leerer Text.
"""

import pytest

from tts.piper import PiperTTS


@pytest.fixture(scope="module")
def tts() -> PiperTTS:
    return PiperTTS()


def test_synthesize_returns_wav_bytes(tts: PiperTTS) -> None:
    result = tts.synthesize("Hallo, ich bin dein IT-Assistent.")
    assert isinstance(result, bytes)
    assert len(result) > 0
    assert result[:4] == b"RIFF"


def test_synthesize_empty_text_returns_empty_bytes(tts: PiperTTS) -> None:
    """Leerer/whitespace-only Text darf nicht crashen."""
    assert tts.synthesize("") == b""
    assert tts.synthesize("   ") == b""


def test_split_sentences_basic() -> None:
    sentences = PiperTTS._split_sentences("Hallo. Wie geht es? Gut!")
    assert sentences == ["Hallo.", "Wie geht es?", "Gut!"]


def test_split_sentences_empty() -> None:
    assert PiperTTS._split_sentences("") == []
    assert PiperTTS._split_sentences("   ") == []


def test_synthesize_streaming_yields_chunks(tts: PiperTTS) -> None:
    chunks = list(tts.synthesize_streaming("Erster Satz. Zweiter Satz."))
    assert len(chunks) == 2
    assert all(c[:4] == b"RIFF" for c in chunks)

"""Pipeline Integration Tests (Phase 6.4).

Achtung: laedt Whisper + Piper + Qwen einmalig pro Modul - dauert ca. 30s.
Mit pytest.mark.slow markiert, kann via `-m "not slow"` uebersprungen werden.
"""

import io

import numpy as np
import pytest
import soundfile as sf

from pipeline import VoicePipeline


@pytest.fixture(scope="module")
def pipeline() -> VoicePipeline:
    return VoicePipeline()


def _silent_wav(duration_s: float = 1.0, sample_rate: int = 16000) -> bytes:
    samples = np.zeros(int(duration_s * sample_rate), dtype=np.float32)
    buf = io.BytesIO()
    sf.write(buf, samples, sample_rate, format="WAV")
    return buf.getvalue()


@pytest.mark.slow
@pytest.mark.integration
@pytest.mark.asyncio
async def test_pipeline_silent_audio_yields_nothing(pipeline: VoicePipeline) -> None:
    chunks = [chunk async for chunk in pipeline.process(_silent_wav())]
    assert chunks == []


@pytest.mark.slow
@pytest.mark.integration
def test_reset_session_clears_history(pipeline: VoicePipeline) -> None:
    pipeline.llm.history.append({"role": "user", "content": "hallo"})
    assert len(pipeline.llm.history) > 1
    pipeline.reset_session()
    assert len(pipeline.llm.history) == 1
    assert pipeline.llm.history[0]["role"] == "system"

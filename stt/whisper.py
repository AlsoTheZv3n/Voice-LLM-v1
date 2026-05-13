"""faster-whisper Wrapper.

Phase 1.1: WhisperSTT-Klasse mit transcribe(audio_bytes) -> str.
Modell wird beim Start einmal geladen.

Hinweis: faster-whisper akzeptiert auch WebM/Opus direkt - intern wird die Audio-Datei
via av/ffmpeg dekodiert. Der WebSocket-Layer schreibt einfach die Browser-Bytes in eine
temp-Datei, das Format wird automatisch erkannt.
"""

import os
import tempfile

from faster_whisper import WhisperModel

from config import settings


class WhisperSTT:
    def __init__(self) -> None:
        compute_type = "float16" if settings.device == "cuda" else "int8"
        print(
            f"[STT] Lade Whisper '{settings.whisper_model_size}' "
            f"(device={settings.device}, compute_type={compute_type})..."
        )
        self.model = WhisperModel(
            settings.whisper_model_size,
            device=settings.device,
            compute_type=compute_type,
        )
        print("[STT] Whisper bereit.")

    def transcribe(self, audio_bytes: bytes) -> str:
        if not audio_bytes:
            return ""

        # Suffix bleibt .wav, faster-whisper erkennt das tatsaechliche Format selbst
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            tmp_path = f.name

        try:
            segments, _info = self.model.transcribe(
                tmp_path,
                language=settings.whisper_language,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 500},
            )
            return "".join(seg.text for seg in segments).strip()
        finally:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

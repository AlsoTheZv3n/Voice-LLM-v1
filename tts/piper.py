"""Piper TTS Wrapper.

Phase 2.2: PiperTTS-Klasse:
- synthesize(text) -> WAV bytes
- synthesize_streaming(text) -> Iterator[bytes] (satzweise)

API-Hinweis: piper-tts 1.4 nutzt PiperVoice.synthesize_wav(text, wave_writer).
"""

import io
import re
import wave
from collections.abc import Iterator

from piper import PiperVoice

from config import settings


class PiperTTS:
    def __init__(self) -> None:
        # Piper laeuft via onnxruntime. Wir lassen es default auf CPU - fuer GPU muesste
        # onnxruntime-gpu installiert sein, was den Image deutlich groesser macht ohne dass
        # der TTS-Schritt der Latenz-Bottleneck waere.
        print(f"[TTS] Lade Piper-Stimme '{settings.piper_model_path}'...")
        self.voice = PiperVoice.load(settings.piper_model_path, use_cuda=False)
        print("[TTS] Piper bereit.")

    def synthesize(self, text: str) -> bytes:
        text = (text or "").strip()
        if not text:
            return b""
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wav_file:
            self.voice.synthesize_wav(text, wav_file)
        return buf.getvalue()

    def synthesize_streaming(self, text: str) -> Iterator[bytes]:
        """Satzweise synthetisieren - reduziert Time-to-First-Audio."""
        for sentence in self._split_sentences(text):
            audio = self.synthesize(sentence)
            if audio:
                yield audio

    @staticmethod
    def _split_sentences(text: str) -> list[str]:
        if not text:
            return []
        parts = re.split(r"(?<=[.!?])\s+", text.strip())
        return [p.strip() for p in parts if p.strip()]

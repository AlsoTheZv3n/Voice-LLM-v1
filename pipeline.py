"""Voice Pipeline Koordinator.

Phase 6.1: STT -> LLM (mit Tools) -> TTS satzweise als async generator,
damit der WebSocket-Layer waehrend der TTS-Synthese schon Chunks rausschickt
(Time-to-First-Audio bleibt niedrig, auch wenn die Gesamtantwort lang ist).
"""

import asyncio
from collections.abc import AsyncIterator

from llm.model import QwenLLM
from stt.whisper import WhisperSTT
from tools.executor import TOOL_MAP
from tools.registry import TOOLS
from tts.piper import PiperTTS


class VoicePipeline:
    def __init__(self) -> None:
        print("[Pipeline] Initialisiere Komponenten...")
        self.stt = WhisperSTT()
        self.tts = PiperTTS()
        # LLM zuletzt - laedt am laengsten
        self.llm = QwenLLM(tool_map=TOOL_MAP, tools=TOOLS)
        print("[Pipeline] Bereit.")

    async def process(self, audio_bytes: bytes) -> AsyncIterator[bytes]:
        """Audio rein, WAV-Chunks satzweise raus.

        Yields nichts bei leerem/stillem Input oder leerer LLM-Antwort.
        STT/LLM/TTS laufen in Worker-Threads, damit der Event-Loop frei bleibt.
        """
        print(f"[Pipeline] Audio empfangen: {len(audio_bytes)} bytes", flush=True)
        text = await asyncio.to_thread(self.stt.transcribe, audio_bytes)
        print(f"[STT] {text!r}", flush=True)
        if not text:
            return

        response = await asyncio.to_thread(self.llm.run, text)
        print(f"[LLM] {response!r}", flush=True)
        if not response:
            return

        sentences = self.tts._split_sentences(response)
        print(f"[TTS] {len(sentences)} Saetze: {sentences!r}", flush=True)
        for i, sentence in enumerate(sentences):
            chunk = await asyncio.to_thread(self.tts.synthesize, sentence)
            print(f"[TTS] Satz {i + 1}: {len(chunk)} bytes", flush=True)
            if chunk:
                yield chunk
        print("[Pipeline] Antwort fertig", flush=True)

    def reset_session(self) -> None:
        self.llm.reset()

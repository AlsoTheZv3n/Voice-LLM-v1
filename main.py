"""FastAPI Entry Point.

Phase 6.2: Finaler Stand - VoicePipeline integriert STT -> LLM (mit Tools+RAG) -> TTS.
"""

import psycopg2
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from config import settings
from pipeline import VoicePipeline

app = FastAPI(title="Voice IT Agent")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Modelle einmal beim App-Start laden (STT, TTS, LLM).
pipeline = VoicePipeline()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/health/db")
def health_db() -> dict:
    try:
        conn = psycopg2.connect(settings.database_url, connect_timeout=3)
        conn.close()
        return {"db": "connected"}
    except Exception as e:
        return {"db": "error", "detail": str(e)}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket) -> None:
    """Phase 6.2 - Audio rein, Agent-Antwort als WAV-Chunks raus.

    Text-Kommandos:
      __RESET__ -> Konversations-History des LLMs zuruecksetzen
    Nach jeder fertigen Audio-Antwort: __END__ als Signal an den Client.
    """
    await ws.accept()
    print("[WS] Client verbunden")
    try:
        while True:
            message = await ws.receive()

            # Disconnect-Frame: receive() liefert {"type": "websocket.disconnect", ...},
            # nach dem keine weiteren receive()-Calls erlaubt sind.
            if message.get("type") == "websocket.disconnect":
                break

            if "text" in message and message["text"] is not None:
                if message["text"] == "__RESET__":
                    pipeline.reset_session()
                    await ws.send_text("__RESET_OK__")
                continue

            audio_bytes = message.get("bytes")
            if not audio_bytes:
                continue

            sent_chunks = 0
            async for chunk in pipeline.process(audio_bytes):
                await ws.send_bytes(chunk)
                sent_chunks += 1

            # __END__ immer senden - der Client soll wissen, dass die Anfrage durch ist.
            # sent_chunks==0 -> Whisper hat nichts erkannt oder LLM hat leer geantwortet.
            if sent_chunks == 0:
                await ws.send_text("__EMPTY__")
            await ws.send_text("__END__")
    except WebSocketDisconnect:
        pass
    finally:
        print("[WS] Client getrennt")

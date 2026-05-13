#!/bin/bash
# Phase 2.1 - Piper-Stimme(n) herunterladen
set -e

VOICES_DIR="tts/voices"
mkdir -p "$VOICES_DIR"

VOICE="de_DE-thorsten-high"
BASE_URL="https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/high"

if [ ! -f "$VOICES_DIR/$VOICE.onnx" ]; then
    echo "==> Lade Piper-Stimme: $VOICE"
    curl -sL -o "$VOICES_DIR/$VOICE.onnx"      "$BASE_URL/$VOICE.onnx"
    curl -sL -o "$VOICES_DIR/$VOICE.onnx.json" "$BASE_URL/$VOICE.onnx.json"
    echo "==> Stimme gespeichert: $VOICES_DIR/$VOICE.onnx"
else
    echo "==> Stimme bereits vorhanden: $VOICES_DIR/$VOICE.onnx"
fi

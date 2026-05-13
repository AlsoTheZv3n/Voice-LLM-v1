#!/bin/bash
# Phase 5.6 - RAG-Docs indexieren
set -e

echo "==> Indexiere IT-Dokumentation..."
PYTHONPATH=. python rag/ingest.py "$@"
echo "==> Fertig"

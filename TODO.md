# TODO

## Bekannte offene Punkte

### Live-Verhalten / Browser
- [ ] **TTS-Audio kommt im Browser nicht an** — bei Sprach-Input via Mikrofon transkribiert Whisper, der Agent antwortet (sichtbar im Server-Log: `[STT] '…'`, `[LLM] '…'`), aber im Browser kommt nur `__END__` ohne dazwischen liegende WAV-Chunks. Mit dem Debug-Output (`[TTS] N Saetze`, `[TTS] Satz i: m bytes`) muss als nächstes geprüft werden, wo es hängt. Verdacht: TTS produziert Bytes, aber `ws.send_bytes` läuft nicht in der erwarteten Reihenfolge oder Browser puffert sie zurück.
- [ ] **MediaRecorder MIME-Type** — Chrome sendet `audio/webm;codecs=opus`. faster-whisper via PyAV dekodiert das, hat aber bei synthetischem Audio (Piper→Whisper-Roundtrip) Erkennungsschwächen ("CPU" → "ZDU"). Auf VAD-Schwelle und Whisper-Modellgröße achten, ggf. auf `small`/`medium` upgraden.

### Setup-Drift
- [ ] **Python 3.12 statt 3.11** — die Doku im `files/`-Ordner ist auf 3.11 ausgelegt, läuft aber auf 3.12. Beim Onboarding klären (Tests grün, kein Risiko).
- [ ] **DB-Port 5434 statt 5432** — wir mussten ausweichen weil 5432 lokal belegt war. In `.env.example` als 5434 dokumentiert.

## Phase 9 — Finetuning (optional, ~1 Woche)

Aus [files/PHASE_9_FINETUNING.md](./files/PHASE_9_FINETUNING.md). Macht den Agent kürzer und tool-affiner.

- [ ] **9.1** Trainingsdaten generieren: ~200 synthetische IT-Support-Konversationen mit Tool-Calls (`training/generate_dataset.py`)
- [ ] **9.2** QLoRA-Training auf GCP A100 Spot via Unsloth (`training/train.py`)
- [ ] **9.3** Modell-Export nach GGUF (`q4_k_m`) mit Unsloth (`training/export.py`)
- [ ] **9.4** GGUF-Variante von [llm/model.py](./llm/model.py) — `llama-cpp-python` statt `transformers` als Backend (optionaler Pfad)
- [ ] **9.5** Evaluation auf Test-Szenarien (Tool-Call-Accuracy, Antwortlänge, Halluzinations-Rate)

## Verbesserungen / Nice-to-have

### Latenz
- [ ] **Streaming-LLM** — Qwen Antwort tokenweise streamen statt komplett warten, dann jeden Satz sofort an TTS weitergeben. Reduziert Time-to-First-Audio drastisch.
- [ ] **VAD am Mikrofon** — Browser-seitig Silence-Detection, automatischer Stop bei 1–2s Stille. Aktuell muss man die Spacebar / Stop-Button drücken.

### Robustheit
- [ ] **Connection-Pool für pgvector** — aktuell hält `VectorStore` eine einzelne psycopg2-Connection. Bei mehreren parallelen `/ws`-Clients könnte das Probleme geben.
- [ ] **Audio-Format-Verhandlung** — Client schickt Browser-default (webm/opus). Wenn ein Client WAV schickt, geht's auch, aber das ist nicht dokumentiert. README-Hinweis ergänzen.
- [ ] **Tool-Timeout-Sanity** — `run_shell` hat Timeout, `manage_service` hat 15s, `network_diagnose` ping=15s. Wenn LLM mehrmals hintereinander Tools aufruft, kann eine Anfrage 60s+ dauern.
- [ ] **Whisper-Modellgröße konfigurierbarer** — `WHISPER_MODEL_SIZE=base` ist Default. `small` oder `medium` deutlich genauer für Deutsch, aber langsamer.

### UI / Bedienung
- [ ] **Transkript & Antwort als Text im Browser anzeigen** — aktuell nur "Agent fertig" + Audio. Sichtbare History wäre praktisch.
- [ ] **Lautstärke-Slider** für TTS-Output.
- [ ] **Auswahl der Whisper-Sprache** im Frontend (de/en/auto).

### Deployment
- [ ] **HTTPS-Cert via Let's Encrypt** — `scripts/gen_ssl_selfsigned.sh` ist nur für Dev. Für Prod certbot + nginx-Reload-Skript einbinden.
- [ ] **Login vor `/ws`** — z.B. Nginx Basic-Auth oder JWT-Cookie. Aktuell ist die WS-Verbindung offen, Tool-Aufrufe lassen sich missbrauchen (Shell-Whitelist schützt, ist aber nicht hart).
- [ ] **Grafana Dashboard** für Latenz pro Stufe (STT / LLM / TTS).

### Code-Hygiene
- [ ] **Logging statt `print()`** — sauberes Logging-Setup mit Level (DEBUG / INFO / WARN). Aktuell printen wir mit `flush=True`.
- [ ] **Health-Endpoint mit Komponenten-Status** — `/health` gibt nur `{"status":"ok"}`. Besser: prüft STT / LLM / TTS ready.
- [ ] **Pre-commit-Hooks** — ruff + mypy automatisch bei jedem Commit.
- [ ] **Integration-Tests fürs LLM** — momentan `@pytest.mark.slow` und nicht im CI. Mit Qwen2.5-0.5B als CI-Variante eine Mini-Suite drauf.

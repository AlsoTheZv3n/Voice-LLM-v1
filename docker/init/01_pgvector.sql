-- Phase 0.4: pgvector + RAG documents Tabelle.
-- Wird vom pgvector/pgvector:pg16 Image automatisch beim ersten DB-Start ausgefuehrt
-- (alle Dateien in /docker-entrypoint-initdb.d laufen einmalig auf einer leeren Datenbank).

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id          SERIAL PRIMARY KEY,
    title       TEXT NOT NULL,
    content     TEXT NOT NULL,
    embedding   vector(768),
    source      TEXT,
    created_at  TIMESTAMP DEFAULT NOW()
);

-- HNSW statt ivfflat - stabil bei beliebig grossen/kleinen Datensaetzen,
-- ivfflat liefert mit < ~100 Eintraegen oft 0 Treffer (Cluster brauchen Training).
CREATE INDEX IF NOT EXISTS documents_embedding_hnsw_idx
    ON documents USING hnsw (embedding vector_cosine_ops);

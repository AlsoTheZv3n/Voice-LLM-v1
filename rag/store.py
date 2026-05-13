"""pgvector Store + Embedding-Modell.

Phase 5.2: VectorStore-Klasse:
- sentence-transformers/paraphrase-multilingual-mpnet-base-v2 (768d)
- _ensure_table (CREATE EXTENSION vector, ivfflat-Index)
- embed, upsert, search (cosine, similarity >= 0.3)
"""

import psycopg2
from sentence_transformers import SentenceTransformer

from config import settings

EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
EMBEDDING_DIM = 768
MIN_SIMILARITY = 0.3


class VectorStore:
    def __init__(self) -> None:
        print(f"[RAG] Lade Embedding-Modell '{EMBEDDING_MODEL_NAME}'...")
        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)
        print("[RAG] Verbinde mit pgvector...")
        self.conn = psycopg2.connect(settings.database_url)
        self.conn.autocommit = False
        self._ensure_table()
        print("[RAG] VectorStore bereit.")

    def _ensure_table(self) -> None:
        with self.conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS documents (
                    id          SERIAL PRIMARY KEY,
                    title       TEXT NOT NULL,
                    content     TEXT NOT NULL,
                    embedding   vector({EMBEDDING_DIM}),
                    source      TEXT,
                    created_at  TIMESTAMP DEFAULT NOW()
                );
                """
            )
            # HNSW ist stabil ueber alle Datasetgroessen - ivfflat braucht zum Trainieren genug Daten
            # und liefert mit < ~100 Eintraegen oft 0 Treffer.
            cur.execute("DROP INDEX IF EXISTS documents_embedding_idx;")
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS documents_embedding_hnsw_idx
                    ON documents USING hnsw (embedding vector_cosine_ops);
                """
            )
        self.conn.commit()

    def embed(self, text: str) -> list[float]:
        return self.model.encode(text, normalize_embeddings=False).tolist()

    def upsert(self, title: str, content: str, source: str | None = None) -> None:
        embedding = self.embed(f"{title}\n{content}")
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO documents (title, content, embedding, source)
                VALUES (%s, %s, %s, %s)
                """,
                (title, content, embedding, source),
            )
        self.conn.commit()

    def clear(self) -> None:
        """Loescht alle Eintraege - praktisch fuer Re-Ingest oder Tests."""
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM documents;")
        self.conn.commit()

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        embedding = self.embed(query)
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT title, content, source,
                       1 - (embedding <=> %s::vector) AS similarity
                FROM documents
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (embedding, embedding, top_k),
            )
            rows = cur.fetchall()

        return [
            {
                "title": title,
                "content": (content or "")[:500],
                "source": source,
                "similarity": round(float(sim), 3),
            }
            for (title, content, source, sim) in rows
            if sim is not None and float(sim) >= MIN_SIMILARITY
        ]

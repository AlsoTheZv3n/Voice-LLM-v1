"""Markdown-Ingest fuer die Knowledge Base.

Phase 5.3:
- chunk_markdown(content, max_chars=800) -> list[str]
- ingest_directory(docs_dir='rag/docs', reset=False) -> int (Anzahl Chunks)
"""

import re
import sys
from pathlib import Path

MIN_CHUNK_CHARS = 50


def chunk_markdown(content: str, max_chars: int = 800) -> list[str]:
    """Teilt Markdown an Ueberschriften und Absaetzen auf."""
    if not content:
        return []

    sections = re.split(r"\n#{1,3} ", content)
    chunks: list[str] = []

    for section in sections:
        if len(section) <= max_chars:
            chunks.append(section.strip())
            continue

        paragraphs = section.split("\n\n")
        current = ""
        for para in paragraphs:
            if len(current) + len(para) < max_chars:
                current += para + "\n\n"
            else:
                if current:
                    chunks.append(current.strip())
                current = para + "\n\n"
        if current:
            chunks.append(current.strip())

    return [c for c in chunks if len(c) >= MIN_CHUNK_CHARS]


def ingest_directory(docs_dir: str = "rag/docs", reset: bool = False) -> int:
    from rag.store import VectorStore  # lokal: Import laedt grosses Modell

    store = VectorStore()
    if reset:
        print("==> Loesche bestehende Eintraege...")
        store.clear()

    docs_path = Path(docs_dir)
    files = sorted(docs_path.rglob("*.md"))
    print(f"==> {len(files)} Markdown-Dateien gefunden in {docs_path}")

    total_chunks = 0
    for file_path in files:
        content = file_path.read_text(encoding="utf-8")
        chunks = chunk_markdown(content)
        for i, chunk in enumerate(chunks):
            title = f"{file_path.stem} (Teil {i + 1})" if len(chunks) > 1 else file_path.stem
            store.upsert(title=title, content=chunk, source=str(file_path))
            total_chunks += 1
            print(f"  + {title}")

    print(f"==> Fertig: {total_chunks} Chunks indexiert")
    return total_chunks


if __name__ == "__main__":
    reset = "--reset" in sys.argv
    ingest_directory(reset=reset)

"""RAG Knowledge-Base als Tool.

Phase 5.4: search_knowledge_base(query, top_k) -> dict.
Nutzt rag.store.VectorStore als Singleton - der wird erst beim ersten Aufruf
instanziiert (lazy), damit Smoke-Tests und Tool-Imports ohne DB/Modell laufen.
"""

from rag.store import VectorStore

_store: VectorStore | None = None


def _get_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
    return _store


def search_knowledge_base(query: str, top_k: int = 3) -> dict:
    try:
        store = _get_store()
        results = store.search(query, top_k=top_k)
    except Exception as e:
        return {"query": query, "results": [], "found": 0, "error": str(e)}

    return {
        "query": query,
        "results": results,
        "found": len(results),
    }

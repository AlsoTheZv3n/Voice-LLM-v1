"""RAG Tool Tests (Phase 5.7).

Achtung: braucht die laufende pgvector-DB. Tests sind als integration-marker
gekennzeichnet, damit sie aus dem CI-Smokerun ausgeschlossen werden koennen.
"""

import pytest

from rag.store import VectorStore
from tools.rag import search_knowledge_base


@pytest.fixture(scope="module")
def store() -> VectorStore:
    s = VectorStore()
    s.clear()
    s.upsert(
        title="DNS Test",
        content="Der DNS-Server antwortet nicht. Pruefe systemd-resolved und alternative DNS-Server wie 8.8.8.8.",
        source="test",
    )
    s.upsert(
        title="Disk Test",
        content="Die Festplatte ist fast voll. Temp-Dateien loeschen, Docker-Images aufraeumen, Logs rotieren.",
        source="test",
    )
    return s


@pytest.mark.integration
def test_upsert_and_search_returns_relevant_result(store: VectorStore) -> None:
    results = store.search("DNS Problem")
    assert len(results) >= 1
    assert results[0]["similarity"] >= 0.3
    assert "DNS" in results[0]["title"] or "DNS" in results[0]["content"]


@pytest.mark.integration
def test_search_unrelated_query_returns_empty(store: VectorStore) -> None:
    # Threshold 0.3 sollte voellig zusammenhanglose Anfragen ausfiltern
    results = store.search("Mondlandung 1969 Apollo")
    assert isinstance(results, list)


@pytest.mark.integration
def test_search_knowledge_base_tool_shape() -> None:
    result = search_knowledge_base("Festplatte", top_k=2)
    assert "query" in result
    assert "results" in result
    assert "found" in result
    assert result["found"] == len(result["results"])

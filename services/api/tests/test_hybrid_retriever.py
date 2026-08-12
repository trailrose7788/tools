from app.adapters.ai.mock_embeddings import MockEmbedder
from app.adapters.retrieval.hybrid import HybridRetriever
from app.adapters.vector.memory_store import InMemoryVectorStore
from app.domain.knowledge import KnowledgeChunk
from app.domain.vector import VectorRecord


class FakeKeywordRepository:
    def search(self, course_id, query, limit=5):
        return [KnowledgeChunk("chunk-keyword", "doc-1", "Routing", "Routing chooses the next hop.")]


def test_hybrid_retriever_deduplicates_keyword_and_vector_hits() -> None:
    embedder = MockEmbedder(dimension=16)
    store = InMemoryVectorStore()
    store.upsert(
        [
            VectorRecord(
                "chunk-keyword", "course-1", "Routing", "Routing chooses the next hop.", embedder.embed("Routing chooses the next hop.")
            )
        ]
    )
    retriever = HybridRetriever(FakeKeywordRepository(), embedder, store)

    results = retriever.search("course-1", "next hop")

    assert [item.chunk_id for item in results] == ["chunk-keyword"]

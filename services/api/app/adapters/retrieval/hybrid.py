from app.domain.knowledge import KnowledgeChunk, KnowledgeRepository
from app.domain.vector import Embedder, VectorStore


class HybridRetriever:
    def __init__(self, keyword_repository: KnowledgeRepository, embedder: Embedder, vector_store: VectorStore):
        self._keyword_repository = keyword_repository
        self._embedder = embedder
        self._vector_store = vector_store

    def search(self, course_id: str, query: str, limit: int = 5) -> list[KnowledgeChunk]:
        keyword_results = self._keyword_repository.search(course_id, query, limit)
        vector_results = self._vector_store.query(course_id, self._embedder.embed(query), limit)
        results = list(keyword_results)
        seen = {chunk.chunk_id for chunk in results}
        for record in vector_results:
            if record.chunk_id in seen:
                continue
            results.append(
                KnowledgeChunk(
                    chunk_id=record.chunk_id,
                    document_id=record.chunk_id,
                    title=record.document_title,
                    content=record.content,
                )
            )
            seen.add(record.chunk_id)
            if len(results) >= limit:
                break
        return results[:limit]

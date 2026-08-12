import re

from app.domain.knowledge import KnowledgeChunk, KnowledgeRepository
from app.domain.vector import Embedder, VectorRecord, VectorStore


class HybridRetriever:
    def __init__(self, keyword_repository: KnowledgeRepository, embedder: Embedder, vector_store: VectorStore):
        self._keyword_repository = keyword_repository
        self._embedder = embedder
        self._vector_store = vector_store

    def search(self, course_id: str, query: str, limit: int = 5) -> list[KnowledgeChunk]:
        list_chunks = getattr(self._keyword_repository, "list_chunks", None)
        if list_chunks is not None:
            records = []
            for chunk in list_chunks(course_id):
                vector = self._embedder.embed(chunk.content)
                records.append(
                    VectorRecord(
                        chunk_id=chunk.chunk_id,
                        course_id=course_id,
                        document_title=chunk.title,
                        content=chunk.content,
                        vector=vector,
                        embedding_dimension=len(vector),
                    )
                )
            self._vector_store.upsert(records)
        keyword_results = self._keyword_repository.search(course_id, query, limit)
        vector_results = self._vector_store.query(course_id, self._embedder.embed(query), limit)
        results = list(keyword_results)
        seen = {chunk.chunk_id for chunk in results}
        for record in vector_results:
            if record.chunk_id in seen:
                continue
            query_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
            content_terms = set(re.findall(r"[a-z0-9]+", record.content.lower()))
            if not query_terms.intersection(content_terms):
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

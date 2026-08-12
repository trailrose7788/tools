from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class VectorRecord:
    chunk_id: str
    course_id: str
    document_title: str
    content: str
    vector: list[float]
    embedding_model: str = "mock-hash"
    embedding_version: str = "v1"
    embedding_dimension: int = 16


class Embedder(Protocol):
    def embed(self, text: str) -> list[float]: ...


class VectorStore(Protocol):
    def upsert(self, records: list[VectorRecord]) -> None: ...

    def query(self, course_id: str, vector: list[float], limit: int = 5) -> list[VectorRecord]: ...

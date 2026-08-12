from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Course:
    course_id: str
    title: str
    description: str | None = None


@dataclass(frozen=True, slots=True)
class KnowledgeDocument:
    document_id: str
    course_id: str
    title: str
    content: str


@dataclass(frozen=True, slots=True)
class KnowledgeChunk:
    chunk_id: str
    document_id: str
    title: str
    content: str


class KnowledgeRepository(Protocol):
    def create_course(self, course: Course) -> Course: ...

    def add_document(self, document: KnowledgeDocument) -> KnowledgeDocument: ...

    def search(self, course_id: str, query: str, limit: int = 5) -> list[KnowledgeChunk]: ...

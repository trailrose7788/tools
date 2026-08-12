from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class KnowledgePoint:
    title: str
    explanation: str


@dataclass(frozen=True, slots=True)
class StudyMaterials:
    summary: str
    knowledge_points: list[KnowledgePoint]
    markdown: str


@dataclass(frozen=True, slots=True)
class KnowledgeSource:
    chunk_id: str
    document_title: str
    content: str


@dataclass(frozen=True, slots=True)
class Answer:
    answer: str
    sources: list[KnowledgeSource]


class AIService(Protocol):
    def generate_study_materials(self, transcript: str) -> StudyMaterials: ...

    def answer_question(self, question: str, sources: list[KnowledgeSource]) -> Answer: ...

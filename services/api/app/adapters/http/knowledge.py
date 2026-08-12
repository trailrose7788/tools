from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.adapters.persistence.knowledge import SqliteKnowledgeRepository
from app.config import Settings, get_settings
from app.domain.knowledge import Course, KnowledgeDocument, KnowledgeRepository

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


class CourseRequest(BaseModel):
    course_id: str = Field(alias="courseId", min_length=1, max_length=128)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2_000)


class DocumentRequest(BaseModel):
    document_id: str = Field(alias="documentId", min_length=1, max_length=128)
    course_id: str = Field(alias="courseId", min_length=1, max_length=128)
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=1_000_000)


class SearchRequest(BaseModel):
    course_id: str = Field(alias="courseId", min_length=1, max_length=128)
    query: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=5, ge=1, le=20)


def get_knowledge_repository(settings: Settings = Depends(get_settings)) -> KnowledgeRepository:
    return SqliteKnowledgeRepository(settings.database_url)


@router.post("/courses")
async def create_course(request: CourseRequest, repository: KnowledgeRepository = Depends(get_knowledge_repository)) -> dict:
    course = repository.create_course(Course(request.course_id, request.title, request.description))
    return {"courseId": course.course_id, "title": course.title}


@router.post("/documents")
async def add_document(request: DocumentRequest, repository: KnowledgeRepository = Depends(get_knowledge_repository)) -> dict:
    document = repository.add_document(KnowledgeDocument(request.document_id, request.course_id, request.title, request.content))
    return {"documentId": document.document_id, "indexed": True}


@router.post("/search")
async def search_knowledge(request: SearchRequest, repository: KnowledgeRepository = Depends(get_knowledge_repository)) -> dict:
    chunks = repository.search(request.course_id, request.query, request.limit)
    return {"sources": [{"chunkId": chunk.chunk_id, "documentTitle": chunk.title, "content": chunk.content} for chunk in chunks]}

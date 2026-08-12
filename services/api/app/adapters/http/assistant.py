from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.adapters.ai.mock_embeddings import MockEmbedder
from app.adapters.ai.provider import build_ai_service
from app.adapters.persistence.ai_notes import SqliteStudyMaterialRepository
from app.adapters.persistence.knowledge import SqliteKnowledgeRepository
from app.adapters.retrieval.hybrid import HybridRetriever
from app.adapters.vector.memory_store import InMemoryVectorStore
from app.config import Settings, get_settings
from app.domain.ai import AIService, KnowledgeSource

router = APIRouter(prefix="/assistant", tags=["assistant"])


class MaterialsRequest(BaseModel):
    session_id: str = Field(default="adhoc", alias="sessionId", min_length=1, max_length=128)
    transcript: str = Field(min_length=1, max_length=200_000)


class SourceRequest(BaseModel):
    chunk_id: str = Field(alias="chunkId", min_length=1, max_length=128)
    document_title: str = Field(alias="documentTitle", min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=20_000)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2_000)
    course_id: str | None = Field(default=None, alias="courseId", max_length=128)
    sources: list[SourceRequest] = Field(default_factory=list, max_length=20)


def get_ai_service(settings: Settings = Depends(get_settings)) -> AIService:
    return build_ai_service(settings)


def get_knowledge_repository(settings: Settings = Depends(get_settings)) -> SqliteKnowledgeRepository:
    return SqliteKnowledgeRepository(settings.database_url)


def get_study_material_repository(
    settings: Settings = Depends(get_settings),
) -> SqliteStudyMaterialRepository:
    return SqliteStudyMaterialRepository(settings.database_url)


def get_retriever(repository: SqliteKnowledgeRepository = Depends(get_knowledge_repository)) -> HybridRetriever:
    return HybridRetriever(repository, MockEmbedder(), InMemoryVectorStore())


@router.post("/materials")
async def generate_materials(
    request: MaterialsRequest,
    service: AIService = Depends(get_ai_service),
    repository: SqliteStudyMaterialRepository = Depends(get_study_material_repository),
) -> dict:
    result = service.generate_study_materials(request.transcript)
    repository.save(request.session_id, result)
    return {
        "sessionId": request.session_id,
        "summary": result.summary,
        "knowledgePoints": [{"title": point.title, "explanation": point.explanation} for point in result.knowledge_points],
        "markdown": result.markdown,
    }


@router.get("/materials/{session_id}")
async def get_materials(
    session_id: str,
    repository: SqliteStudyMaterialRepository = Depends(get_study_material_repository),
) -> dict:
    result = repository.get(session_id)
    if result is None:
        return {"sessionId": session_id, "summary": None, "knowledgePoints": [], "markdown": None}
    return {
        "sessionId": session_id,
        "summary": result.summary,
        "knowledgePoints": [{"title": point.title, "explanation": point.explanation} for point in result.knowledge_points],
        "markdown": result.markdown,
    }


@router.post("/ask")
async def ask_question(
    request: AskRequest,
    service: AIService = Depends(get_ai_service),
    repository: SqliteKnowledgeRepository = Depends(get_knowledge_repository),
    retriever: HybridRetriever = Depends(get_retriever),
) -> dict:
    source_requests = request.sources
    if request.course_id and not source_requests:
        source_requests = [
            SourceRequest(
                chunkId=chunk.chunk_id,
                documentTitle=chunk.title,
                content=chunk.content,
            )
            for chunk in retriever.search(request.course_id, request.question)
        ]
    result = service.answer_question(
        request.question,
        [
            KnowledgeSource(
                chunk_id=source.chunk_id,
                document_title=source.document_title,
                content=source.content,
            )
            for source in source_requests
        ],
    )
    message_id = repository.save_answer(
        request.course_id,
        request.question,
        result.answer,
        [source.chunk_id for source in result.sources],
    )
    return {
        "messageId": message_id,
        "answer": result.answer,
        "sources": [{"chunkId": source.chunk_id, "documentTitle": source.document_title} for source in result.sources],
    }

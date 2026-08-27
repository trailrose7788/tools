from hashlib import sha256

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.adapters.documents.mock_parser import MockDocumentParser
from app.adapters.persistence.knowledge import SqliteKnowledgeRepository
from app.config import Settings, get_settings
from app.domain.knowledge import Course, KnowledgeDocument, KnowledgeRepository

router = APIRouter(prefix="/knowledge", tags=["knowledge"])
MAX_DOCUMENT_BYTES = 10 * 1024 * 1024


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


def get_document_parser() -> MockDocumentParser:
    return MockDocumentParser()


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


@router.post("/documents/upload", status_code=201)
async def upload_document(
    course_id: str = Form(min_length=1, max_length=128, alias="courseId"),
    title: str = Form(min_length=1, max_length=200),
    file: UploadFile = File(...),
    repository: SqliteKnowledgeRepository = Depends(get_knowledge_repository),
    parser: MockDocumentParser = Depends(get_document_parser),
) -> dict[str, object]:
    filename = file.filename or ""
    suffix = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    signatures = {"pdf": (b"%PDF",), "pptx": (b"PK\x03\x04",), "ppt": (b"\xd0\xcf\x11\xe0",)}
    if suffix not in signatures:
        raise HTTPException(
            status_code=415,
            detail={"code": "UNSUPPORTED_DOCUMENT", "message": "Only PDF, PPT, and PPTX are supported."},
        )
    payload = await file.read(MAX_DOCUMENT_BYTES + 1)
    if len(payload) > MAX_DOCUMENT_BYTES:
        raise HTTPException(
            status_code=413,
            detail={"code": "DOCUMENT_TOO_LARGE", "message": "Document exceeds the size limit."},
        )
    if not any(payload.startswith(signature) for signature in signatures[suffix]):
        raise HTTPException(
            status_code=415,
            detail={"code": "UNSUPPORTED_DOCUMENT", "message": "Document signature does not match its extension."},
        )
    parsed = parser.parse(filename, file.content_type or "", payload)
    # Uploads are self-contained for desktop/offline use; create a placeholder course when needed.
    repository.create_course(Course(course_id, course_id))
    document_id = sha256(f"{course_id}:{sha256(payload).hexdigest()}".encode()).hexdigest()[:32]
    repository.add_parsed_document(
        KnowledgeDocument(document_id, course_id, title, ""),
        parsed,
    )
    return {
        "documentId": document_id,
        "indexed": True,
        "sourceType": parsed.source_type,
        "sectionCount": len(parsed.sections),
    }

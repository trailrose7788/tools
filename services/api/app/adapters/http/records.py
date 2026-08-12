from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.adapters.exports.markdown import MarkdownExporter
from app.adapters.exports.pdf import PdfExporter
from app.adapters.persistence.ai_notes import SqliteStudyMaterialRepository
from app.adapters.persistence.records import SqliteRecordRepository
from app.config import Settings, get_settings
from app.domain.exports import ExportDocument
from app.domain.records import ClassroomRecord, RecordSegment

router = APIRouter(tags=["records"])


class RecordSegmentRequest(BaseModel):
    start_ms: int = Field(alias="startMs", ge=0)
    end_ms: int = Field(alias="endMs", ge=0)
    english: str = Field(min_length=1, max_length=10000)
    chinese: str | None = Field(default=None, max_length=10000)


class SaveRecordRequest(BaseModel):
    session_id: str = Field(alias="sessionId", min_length=1, max_length=128)
    title: str = Field(default="Untitled class", min_length=1, max_length=200)
    segments: list[RecordSegmentRequest] = Field(max_length=10000)
    course_id: str | None = Field(default=None, alias="courseId", max_length=128)


class SaveRecordResponse(BaseModel):
    session_id: str = Field(alias="sessionId")
    saved: bool


def get_record_repository(settings: Settings = Depends(get_settings)) -> SqliteRecordRepository:
    return SqliteRecordRepository(settings.database_url)


def get_study_material_repository(settings: Settings = Depends(get_settings)) -> SqliteStudyMaterialRepository:
    return SqliteStudyMaterialRepository(settings.database_url)


@router.post("/records", response_model=SaveRecordResponse)
async def save_record(
    request: SaveRecordRequest,
    repository: SqliteRecordRepository = Depends(get_record_repository),
) -> SaveRecordResponse:
    record = ClassroomRecord(
        session_id=request.session_id,
        title=request.title,
        created_at=datetime.now(UTC),
        segments=[
            RecordSegment(
                start_ms=segment.start_ms,
                end_ms=segment.end_ms,
                english=segment.english,
                chinese=segment.chinese,
            )
            for segment in request.segments
        ],
        course_id=request.course_id,
    )
    repository.save(record)
    return SaveRecordResponse(sessionId=record.session_id, saved=True)


@router.get("/records/{session_id}/export")
async def export_record(
    session_id: str,
    format: str = Query(default="markdown", pattern="^(markdown|pdf)$"),
    repository: SqliteRecordRepository = Depends(get_record_repository),
    materials_repository: SqliteStudyMaterialRepository = Depends(get_study_material_repository),
) -> Response:
    record = repository.get(session_id)
    if record is None:
        raise HTTPException(status_code=404, detail={"code": "RECORD_NOT_FOUND", "message": "Classroom record not found."})
    document = ExportDocument(record=record, materials=materials_repository.get(session_id))
    if format == "pdf":
        return Response(
            content=PdfExporter().export(document),
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="lecture-{session_id}.pdf"'},
        )
    return Response(
        content=MarkdownExporter().export(document),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="lecture-{session_id}.md"'},
    )

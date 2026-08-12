from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.adapters.persistence.sessions import SqliteSessionRepository
from app.config import Settings, get_settings
from app.domain.sessions import ClassroomSession, SessionRepository

router = APIRouter(prefix="/sessions", tags=["sessions"])


class CreateSessionRequest(BaseModel):
    session_id: str = Field(alias="sessionId", min_length=1, max_length=128)
    title: str = Field(min_length=1, max_length=200)
    course_id: str | None = Field(default=None, alias="courseId", max_length=128)


def get_session_repository(settings: Settings = Depends(get_settings)) -> SessionRepository:
    return SqliteSessionRepository(settings.database_url)


def session_response(session: ClassroomSession) -> dict[str, object]:
    return {
        "sessionId": session.session_id,
        "courseId": session.course_id,
        "title": session.title,
        "createdAt": session.created_at.isoformat(),
        "endedAt": session.ended_at.isoformat() if session.ended_at else None,
        "status": session.status,
    }


@router.post("", status_code=201)
async def create_session(
    request: CreateSessionRequest,
    repository: SessionRepository = Depends(get_session_repository),
) -> dict[str, object]:
    session = repository.create(
        ClassroomSession(
            session_id=request.session_id,
            title=request.title,
            course_id=request.course_id,
            created_at=datetime.now(UTC),
        )
    )
    return session_response(session)


@router.post("/{session_id}/end")
async def end_session(
    session_id: str,
    repository: SessionRepository = Depends(get_session_repository),
) -> dict[str, object]:
    session = repository.end(session_id, datetime.now(UTC))
    if session is None:
        raise HTTPException(status_code=404, detail={"code": "SESSION_NOT_FOUND", "message": "Session not found."})
    return session_response(session)


@router.get("")
async def list_sessions(
    query: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=50, ge=1, le=200),
    repository: SessionRepository = Depends(get_session_repository),
) -> dict[str, object]:
    sessions = repository.list(query, limit)
    return {"items": [session_response(session) for session in sessions]}

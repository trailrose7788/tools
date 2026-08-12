from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True, slots=True)
class ClassroomSession:
    session_id: str
    title: str
    created_at: datetime
    course_id: str | None = None
    ended_at: datetime | None = None

    @property
    def status(self) -> str:
        return "ended" if self.ended_at else "active"


class SessionRepository(Protocol):
    def create(self, session: ClassroomSession) -> ClassroomSession: ...

    def end(self, session_id: str, ended_at: datetime) -> ClassroomSession | None: ...

    def list(self, query: str | None = None, limit: int = 50) -> list[ClassroomSession]: ...

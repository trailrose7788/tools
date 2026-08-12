from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class RecordSegment:
    start_ms: int
    end_ms: int
    english: str
    chinese: str | None = None


@dataclass(frozen=True, slots=True)
class ClassroomRecord:
    session_id: str
    title: str
    created_at: datetime
    segments: list[RecordSegment]
    course_id: str | None = None

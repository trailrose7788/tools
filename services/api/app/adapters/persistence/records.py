import json
import sqlite3
from datetime import datetime
from pathlib import Path

from app.adapters.persistence.migrations import SqliteMigrationRunner
from app.domain.records import ClassroomRecord, RecordSegment


class SqliteRecordRepository:
    def __init__(self, database_url: str):
        self._path = database_url.removeprefix("sqlite:///")
        Path(self._path).parent.mkdir(parents=True, exist_ok=True)
        SqliteMigrationRunner(database_url).run()
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self._path)

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS classroom_records (
                    session_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    segments_json TEXT NOT NULL
                )
                ;
                CREATE TABLE IF NOT EXISTS classroom_sessions (
                    session_id TEXT PRIMARY KEY,
                    course_id TEXT,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS transcript_segments (
                    segment_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL REFERENCES classroom_sessions(session_id) ON DELETE CASCADE,
                    sequence_no INTEGER NOT NULL,
                    start_ms INTEGER NOT NULL,
                    end_ms INTEGER NOT NULL,
                    english TEXT NOT NULL,
                    chinese TEXT,
                    UNIQUE(session_id, sequence_no)
                );
                """
            )

    def save(self, record: ClassroomRecord) -> ClassroomRecord:
        segments = [
            {
                "startMs": segment.start_ms,
                "endMs": segment.end_ms,
                "english": segment.english,
                "chinese": segment.chinese,
            }
            for segment in record.segments
        ]
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO classroom_records(session_id, title, created_at, segments_json)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    title = excluded.title,
                    created_at = excluded.created_at,
                    segments_json = excluded.segments_json
                """,
                (
                    record.session_id,
                    record.title,
                    record.created_at.isoformat(),
                    json.dumps(segments),
                ),
            )
            connection.execute(
                "INSERT INTO classroom_sessions(session_id, course_id, title, created_at) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(session_id) DO UPDATE SET course_id = excluded.course_id, "
                "title = excluded.title, created_at = excluded.created_at",
                (record.session_id, record.course_id, record.title, record.created_at.isoformat()),
            )
            connection.execute("DELETE FROM transcript_segments WHERE session_id = ?", (record.session_id,))
            for index, segment in enumerate(record.segments):
                connection.execute(
                    "INSERT INTO transcript_segments(segment_id, session_id, sequence_no, start_ms, end_ms, english, chinese) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        f"{record.session_id}-{index}",
                        record.session_id,
                        index,
                        segment.start_ms,
                        segment.end_ms,
                        segment.english,
                        segment.chinese,
                    ),
                )
        return record

    def get(self, session_id: str) -> ClassroomRecord | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT session_id, title, created_at, segments_json FROM classroom_records WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        if row is None:
            return None
        return ClassroomRecord(
            session_id=row[0],
            title=row[1],
            created_at=datetime.fromisoformat(row[2]),
            segments=[
                RecordSegment(
                    start_ms=item["startMs"],
                    end_ms=item["endMs"],
                    english=item["english"],
                    chinese=item.get("chinese"),
                )
                for item in json.loads(row[3])
            ],
        )

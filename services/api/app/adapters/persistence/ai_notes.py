import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from app.adapters.persistence.knowledge import SqliteKnowledgeRepository
from app.domain.ai import KnowledgePoint, StudyMaterials


class SqliteStudyMaterialRepository:
    def __init__(self, database_url: str):
        self._path = database_url.removeprefix("sqlite:///")
        self._uri = self._path == ":memory:"
        if self._uri:
            self._path = "file:lectureai-notes?mode=memory&cache=shared"
            self._anchor = sqlite3.connect(self._path, uri=True)
        Path(self._path).parent.mkdir(parents=True, exist_ok=True)
        SqliteKnowledgeRepository(database_url)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._path, uri=self._uri, timeout=30)
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA busy_timeout=30000")
        return connection

    def save(self, session_id: str, materials: StudyMaterials) -> StudyMaterials:
        note_id = f"note-{session_id}"
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO ai_notes(note_id, session_id, summary, markdown, created_at) "
                "VALUES (?, ?, ?, ?, ?) ON CONFLICT(note_id) DO UPDATE SET "
                "summary = excluded.summary, markdown = excluded.markdown, created_at = excluded.created_at",
                (
                    note_id,
                    session_id,
                    materials.summary,
                    materials.markdown,
                    datetime.now(UTC).isoformat(),
                ),
            )
            connection.execute("DELETE FROM knowledge_points WHERE note_id = ?", (note_id,))
            for point in materials.knowledge_points:
                connection.execute(
                    "INSERT INTO knowledge_points(point_id, note_id, title, explanation) VALUES (?, ?, ?, ?)",
                    (str(uuid4()), note_id, point.title, point.explanation),
                )
        return materials

    def get(self, session_id: str) -> StudyMaterials | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT note_id, summary, markdown FROM ai_notes WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            if row is None:
                return None
            points = connection.execute(
                "SELECT title, explanation FROM knowledge_points WHERE note_id = ? ORDER BY rowid",
                (row[0],),
            ).fetchall()
        return StudyMaterials(
            summary=row[1],
            markdown=row[2],
            knowledge_points=[KnowledgePoint(title=point[0], explanation=point[1]) for point in points],
        )

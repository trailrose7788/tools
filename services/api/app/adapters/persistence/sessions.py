import sqlite3
from datetime import datetime
from pathlib import Path

from app.adapters.persistence.migrations import SqliteMigrationRunner
from app.domain.sessions import ClassroomSession, SessionRepository


class SqliteSessionRepository(SessionRepository):
    def __init__(self, database_url: str):
        self._path = database_url.removeprefix("sqlite:///")
        Path(self._path).parent.mkdir(parents=True, exist_ok=True)
        SqliteMigrationRunner(database_url).run()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self._path)

    def create(self, session: ClassroomSession) -> ClassroomSession:
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO classroom_sessions(session_id, course_id, title, created_at) "
                "VALUES (?, ?, ?, ?) ON CONFLICT(session_id) DO UPDATE SET "
                "course_id = excluded.course_id, title = excluded.title",
                (
                    session.session_id,
                    session.course_id,
                    session.title,
                    session.created_at.isoformat(),
                ),
            )
        return session

    def end(self, session_id: str, ended_at: datetime) -> ClassroomSession | None:
        with self._connect() as connection:
            connection.execute(
                "UPDATE classroom_sessions SET ended_at = ? WHERE session_id = ?",
                (ended_at.isoformat(), session_id),
            )
            row = connection.execute(
                "SELECT session_id, course_id, title, created_at, ended_at "
                "FROM classroom_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        return self._map(row) if row else None

    def list(self, query: str | None = None, limit: int = 50) -> list[ClassroomSession]:
        statement = (
            "SELECT session_id, course_id, title, created_at, ended_at "
            "FROM classroom_sessions"
        )
        parameters: list[object] = []
        if query:
            statement += " WHERE title LIKE ? OR course_id LIKE ?"
            search = f"%{query}%"
            parameters.extend([search, search])
        statement += " ORDER BY created_at DESC LIMIT ?"
        parameters.append(limit)
        with self._connect() as connection:
            rows = connection.execute(statement, parameters).fetchall()
        return [self._map(row) for row in rows]

    @staticmethod
    def _map(row: tuple[object, ...]) -> ClassroomSession:
        return ClassroomSession(
            session_id=str(row[0]),
            course_id=str(row[1]) if row[1] is not None else None,
            title=str(row[2]),
            created_at=datetime.fromisoformat(str(row[3])),
            ended_at=datetime.fromisoformat(str(row[4])) if row[4] else None,
        )

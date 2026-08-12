import sqlite3
from pathlib import Path


class SqliteMigrationRunner:
    def __init__(self, database_url: str):
        self._path = database_url.removeprefix("sqlite:///")
        Path(self._path).parent.mkdir(parents=True, exist_ok=True)

    def run(self) -> None:
        with sqlite3.connect(self._path) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS schema_migrations ("
                "version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            applied = {
                row[0]
                for row in connection.execute("SELECT version FROM schema_migrations")
            }
            if 1 not in applied:
                connection.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS classroom_sessions (
                        session_id TEXT PRIMARY KEY,
                        course_id TEXT,
                        title TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        ended_at TEXT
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
                    CREATE INDEX IF NOT EXISTS idx_sessions_created_at
                        ON classroom_sessions(created_at DESC);
                    CREATE INDEX IF NOT EXISTS idx_sessions_course_id
                        ON classroom_sessions(course_id);
                    CREATE INDEX IF NOT EXISTS idx_segments_session_id
                        ON transcript_segments(session_id, sequence_no);
                    INSERT INTO schema_migrations(version) VALUES (1);
                    """
                )
                columns = {
                    row[1]
                    for row in connection.execute("PRAGMA table_info(classroom_sessions)")
                }
                if "ended_at" not in columns:
                    connection.execute("ALTER TABLE classroom_sessions ADD COLUMN ended_at TEXT")

import sqlite3

from app.adapters.persistence.migrations import SqliteMigrationRunner


def test_migrations_are_idempotent_and_record_schema_version(tmp_path) -> None:
    database_url = f"sqlite:///{tmp_path / 'lectureai.db'}"

    SqliteMigrationRunner(database_url).run()
    SqliteMigrationRunner(database_url).run()

    connection = sqlite3.connect(tmp_path / "lectureai.db")
    version = connection.execute("SELECT version FROM schema_migrations").fetchone()
    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'classroom_sessions'"
    ).fetchone()

    assert version == (1,)
    assert tables == ("classroom_sessions",)

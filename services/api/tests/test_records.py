from datetime import UTC, datetime

from app.adapters.persistence.records import SqliteRecordRepository
from app.domain.records import ClassroomRecord, RecordSegment


def test_sqlite_record_repository_round_trips_a_record(tmp_path) -> None:
    repository = SqliteRecordRepository(f"sqlite:///{tmp_path / 'records.db'}")
    record = ClassroomRecord(
        session_id="session-1",
        title="Algorithms",
        created_at=datetime(2026, 8, 12, tzinfo=UTC),
        segments=[RecordSegment(start_ms=0, end_ms=500, english="Hello.", chinese="你好。")],
    )

    saved = repository.save(record)

    assert repository.get(saved.session_id) == record

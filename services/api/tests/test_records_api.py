from httpx import ASGITransport, AsyncClient

from app.adapters.http.records import get_record_repository
from app.adapters.persistence.records import SqliteRecordRepository
from app.main import app


async def test_save_record_persists_bilingual_segments(tmp_path) -> None:
    repository = SqliteRecordRepository(f"sqlite:///{tmp_path / 'records.db'}")
    app.dependency_overrides[get_record_repository] = lambda: repository
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/records",
                json={
                    "sessionId": "session-api",
                    "title": "Networks",
                    "segments": [
                        {
                            "startMs": 0,
                            "endMs": 800,
                            "english": "Packets move.",
                            "chinese": "数据包在移动。",
                        }
                    ],
                },
            )
        assert response.status_code == 200
        assert response.json() == {"sessionId": "session-api", "saved": True}
        assert repository.get("session-api") is not None
    finally:
        app.dependency_overrides.clear()

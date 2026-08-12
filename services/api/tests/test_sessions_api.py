from httpx import ASGITransport, AsyncClient

from app.adapters.http.sessions import get_session_repository
from app.adapters.persistence.sessions import SqliteSessionRepository
from app.main import app


async def test_session_api_creates_ends_lists_and_searches_sessions(tmp_path) -> None:
    repository = SqliteSessionRepository(f"sqlite:///{tmp_path / 'sessions.db'}")
    app.dependency_overrides[get_session_repository] = lambda: repository
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            created = await client.post(
                "/api/v1/sessions",
                json={"sessionId": "session-1", "courseId": "cs101", "title": "Routing lecture"},
            )
            ended = await client.post("/api/v1/sessions/session-1/end")
            listed = await client.get("/api/v1/sessions", params={"query": "routing"})
        assert created.status_code == 201
        assert created.json()["status"] == "active"
        assert ended.status_code == 200
        assert ended.json()["status"] == "ended"
        assert listed.json()["items"][0]["sessionId"] == "session-1"
    finally:
        app.dependency_overrides.clear()

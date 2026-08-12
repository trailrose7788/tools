import json

from httpx import ASGITransport, AsyncClient

from app.main import app


async def test_http_requests_have_correlatable_redacted_logs(caplog):
    caplog.set_level("INFO", logger="lectureai.http")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health", headers={"x-request-id": "request-test"})

    assert response.headers["x-request-id"] == "request-test"
    event = next(json.loads(record.message) for record in caplog.records if record.name == "lectureai.http")
    assert event == {
        "event": "http_request",
        "requestId": "request-test",
        "method": "GET",
        "path": "/api/v1/health",
        "statusClass": "2xx",
        "durationMs": event["durationMs"],
    }
    assert "token" not in event
    assert "body" not in event

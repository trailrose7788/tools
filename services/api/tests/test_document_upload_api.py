from httpx import ASGITransport, AsyncClient

from app.adapters.http.knowledge import get_knowledge_repository
from app.adapters.persistence.knowledge import SqliteKnowledgeRepository
from app.main import app


async def test_document_upload_indexes_a_pdf_fixture(tmp_path) -> None:
    repository = SqliteKnowledgeRepository(f"sqlite:///{tmp_path / 'knowledge.db'}")
    app.dependency_overrides[get_knowledge_repository] = lambda: repository
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/knowledge/documents/upload",
                data={"courseId": "course-1", "title": "Routing slides"},
                files={"file": ("routing.pdf", b"%PDF-1.7\nPAGE 1\nRouting chooses the next hop.", "application/pdf")},
            )
        assert response.status_code == 201
        assert response.json()["indexed"] is True
        assert response.json()["sourceType"] == "pdf"
        assert repository.search("course-1", "next hop")
    finally:
        app.dependency_overrides.clear()


async def test_document_upload_rejects_mismatched_file_signature(tmp_path) -> None:
    repository = SqliteKnowledgeRepository(f"sqlite:///{tmp_path / 'knowledge.db'}")
    app.dependency_overrides[get_knowledge_repository] = lambda: repository
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/knowledge/documents/upload",
                data={"courseId": "course-1", "title": "Bad slides"},
                files={"file": ("slides.pptx", b"plain text", "application/octet-stream")},
            )
        assert response.status_code == 415
        assert response.json()["error"]["code"] == "UNSUPPORTED_DOCUMENT"
    finally:
        app.dependency_overrides.clear()

from httpx import ASGITransport, AsyncClient

from app.adapters.http.assistant import get_ai_service, get_knowledge_repository
from app.adapters.http.knowledge import get_knowledge_repository as get_knowledge_http_repository
from app.adapters.persistence.knowledge import SqliteKnowledgeRepository
from app.main import app


async def test_generate_study_materials_returns_markdown_and_points() -> None:
    app.dependency_overrides[get_ai_service] = lambda: __import__(
        "app.adapters.ai.mock_service", fromlist=["MockAIService"]
    ).MockAIService()
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/assistant/materials",
                json={"transcript": "Routing chooses the next hop."},
            )
        assert response.status_code == 200
        assert response.json()["markdown"].startswith("# Class notes")
        assert response.json()["knowledgePoints"]
    finally:
        app.dependency_overrides.clear()


async def test_generate_materials_requires_session_and_can_be_retrieved() -> None:
    app.dependency_overrides[get_ai_service] = lambda: __import__(
        "app.adapters.ai.mock_service", fromlist=["MockAIService"]
    ).MockAIService()
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/assistant/materials",
                json={"sessionId": "session-ai", "transcript": "Routing chooses the next hop."},
            )
            retrieved = await client.get("/api/v1/assistant/materials/session-ai")
        assert response.status_code == 200
        assert response.json()["sessionId"] == "session-ai"
        assert retrieved.status_code == 200
        assert retrieved.json()["markdown"].startswith("# Class notes")
    finally:
        app.dependency_overrides.clear()


async def test_ask_returns_citations_from_knowledge_base() -> None:
    app.dependency_overrides[get_ai_service] = lambda: __import__(
        "app.adapters.ai.mock_service", fromlist=["MockAIService"]
    ).MockAIService()
    try:
        repository = SqliteKnowledgeRepository(":memory:")
        app.dependency_overrides[get_knowledge_repository] = lambda: repository
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/assistant/ask",
                json={
                    "question": "What chooses the next hop?",
                    "sources": [
                        {
                            "chunkId": "chunk-1",
                            "documentTitle": "Networks",
                            "content": "Routing chooses the next hop.",
                        }
                    ],
                },
            )
        assert response.status_code == 200
        assert response.json()["sources"][0]["chunkId"] == "chunk-1"
    finally:
        app.dependency_overrides.clear()


async def test_rag_flow_indexes_course_material_and_answers_with_citation(tmp_path) -> None:
    repository = SqliteKnowledgeRepository(f"sqlite:///{tmp_path / 'rag.db'}")
    app.dependency_overrides[get_knowledge_http_repository] = lambda: repository
    app.dependency_overrides[get_knowledge_repository] = lambda: repository
    app.dependency_overrides[get_ai_service] = lambda: __import__(
        "app.adapters.ai.mock_service", fromlist=["MockAIService"]
    ).MockAIService()
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            course_response = await client.post(
                "/api/v1/knowledge/courses",
                json={"courseId": "course-rag", "title": "Networks"},
            )
            document_response = await client.post(
                "/api/v1/knowledge/documents",
                json={
                    "documentId": "doc-rag",
                    "courseId": "course-rag",
                    "title": "Routing",
                    "content": "Routing chooses the next hop.",
                },
            )
            answer_response = await client.post(
                "/api/v1/assistant/ask",
                json={"courseId": "course-rag", "question": "What chooses the next hop?"},
            )
        assert course_response.status_code == 200
        assert document_response.status_code == 200
        assert answer_response.json()["messageId"]
        assert answer_response.json()["sources"][0]["chunkId"] == "doc-rag-0"
        with repository._connect() as connection:
            citation_count = connection.execute("SELECT COUNT(*) FROM qa_citations").fetchone()[0]
        assert citation_count == 1
    finally:
        app.dependency_overrides.clear()


async def test_rag_flow_returns_no_evidence_for_unrelated_course_question(tmp_path) -> None:
    repository = SqliteKnowledgeRepository(f"sqlite:///{tmp_path / 'isolated-rag.db'}")
    app.dependency_overrides[get_knowledge_repository] = lambda: repository
    app.dependency_overrides[get_ai_service] = lambda: __import__(
        "app.adapters.ai.mock_service", fromlist=["MockAIService"]
    ).MockAIService()
    try:
        repository.create_course(__import__("app.domain.knowledge", fromlist=["Course"]).Course("course-a", "Networks"))
        repository.add_document(
            __import__("app.domain.knowledge", fromlist=["KnowledgeDocument"]).KnowledgeDocument(
                "doc-a", "course-a", "Routing", "Routing chooses the next hop."
            )
        )
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/assistant/ask",
                json={"courseId": "course-a", "question": "How does memory isolation work?"},
            )
        assert response.status_code == 200
        assert response.json()["sources"] == []
        assert "could not find" in response.json()["answer"].lower()
    finally:
        app.dependency_overrides.clear()

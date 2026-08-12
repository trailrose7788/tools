from app.adapters.documents.mock_parser import MockDocumentParser
from app.adapters.persistence.knowledge import SqliteKnowledgeRepository
from app.domain.knowledge import Course, KnowledgeDocument


def test_knowledge_repository_chunks_and_searches_course_material(tmp_path) -> None:
    repository = SqliteKnowledgeRepository(f"sqlite:///{tmp_path / 'knowledge.db'}")
    repository.create_course(Course(course_id="course-1", title="Networks"))
    repository.add_document(
        KnowledgeDocument(
            document_id="doc-1",
            course_id="course-1",
            title="Routing",
            content="Routing chooses the next hop. Packets follow the route.",
        )
    )

    results = repository.search("course-1", "routing")

    assert results[0].chunk_id == "doc-1-0"
    assert "next hop" in results[0].content


def test_mock_document_parser_returns_source_aware_text() -> None:
    parsed = MockDocumentParser().parse(
        filename="routing.pdf",
        content_type="application/pdf",
        payload=b"%PDF-1.7\nPAGE 1\nRouting chooses the next hop.",
    )

    assert parsed.source_type == "pdf"
    assert parsed.sections[0].location == "page:1"
    assert "next hop" in parsed.sections[0].text

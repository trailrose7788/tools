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

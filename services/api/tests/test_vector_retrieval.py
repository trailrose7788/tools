from app.adapters.ai.mock_embeddings import MockEmbedder
from app.adapters.persistence.knowledge import SqliteKnowledgeRepository
from app.adapters.vector.memory_store import InMemoryVectorStore
from app.domain.vector import VectorRecord


def test_mock_embedder_and_vector_store_return_course_scoped_sources() -> None:
    embedder = MockEmbedder(dimension=16)
    store = InMemoryVectorStore()
    store.upsert(
        [
            VectorRecord(
                chunk_id="chunk-network",
                course_id="course-networks",
                document_title="Routing",
                content="Routing chooses the next hop.",
                vector=embedder.embed("Routing chooses the next hop."),
            ),
            VectorRecord(
                chunk_id="chunk-os",
                course_id="course-os",
                document_title="Processes",
                content="Processes have isolated memory.",
                vector=embedder.embed("Processes have isolated memory."),
            ),
        ]
    )

    results = store.query(
        course_id="course-networks",
        vector=embedder.embed("Which component chooses the next hop?"),
        limit=3,
    )

    assert [item.chunk_id for item in results] == ["chunk-network"]


def test_knowledge_schema_tracks_embedding_metadata(tmp_path):
    repository = SqliteKnowledgeRepository(str(tmp_path / "lecture.db"))

    with repository._connect() as connection:
        columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(knowledge_embeddings)").fetchall()
        }

    assert columns == {
        "chunk_id",
        "embedding_model",
        "embedding_version",
        "embedding_dimension",
        "vector_json",
        "created_at",
    }

from app.adapters.persistence.ai_notes import SqliteStudyMaterialRepository
from app.domain.ai import KnowledgePoint, StudyMaterials


def test_study_material_repository_upserts_and_reads_session_materials(tmp_path) -> None:
    repository = SqliteStudyMaterialRepository(f"sqlite:///{tmp_path / 'notes.db'}")
    materials = StudyMaterials(
        summary="Routing fundamentals.",
        knowledge_points=[KnowledgePoint(title="Routing", explanation="Chooses a next hop.")],
        markdown="# Class notes\n\nRouting fundamentals.",
    )

    repository.save("session-1", materials)
    repository.save("session-1", StudyMaterials("Updated.", [], "# Updated"))

    saved = repository.get("session-1")
    assert saved is not None
    assert saved.summary == "Updated."
    assert saved.knowledge_points == []

from app.adapters.ai.mock_service import MockAIService
from app.domain.ai import KnowledgeSource


def test_mock_ai_service_generates_summary_points_and_markdown() -> None:
    service = MockAIService()
    transcript = "Packets move across the network. Routing chooses the next hop."

    result = service.generate_study_materials(transcript)

    assert result.summary.startswith("This class covers:")
    assert len(result.knowledge_points) == 2
    assert result.markdown.startswith("# Class notes")


def test_mock_ai_service_answers_with_sources() -> None:
    service = MockAIService()
    answer = service.answer_question(
        "What chooses the next hop?",
        [KnowledgeSource(chunk_id="chunk-1", document_title="Networks", content="Routing chooses the next hop.")],
    )

    assert "Routing" in answer.answer
    assert answer.sources[0].chunk_id == "chunk-1"

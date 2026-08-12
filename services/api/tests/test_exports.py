from datetime import UTC, datetime

from app.adapters.exports.markdown import MarkdownExporter
from app.adapters.exports.pdf import PdfExporter
from app.domain.ai import KnowledgePoint, StudyMaterials
from app.domain.exports import ExportDocument
from app.domain.records import ClassroomRecord, RecordSegment


def sample_document() -> ExportDocument:
    record = ClassroomRecord(
        session_id="session-1",
        title="Networks",
        created_at=datetime(2026, 8, 12, tzinfo=UTC),
        segments=[RecordSegment(0, 800, "Routing chooses the next hop.", "路由选择下一跳。")],
    )
    materials = StudyMaterials(
        summary="Routing fundamentals.",
        knowledge_points=[KnowledgePoint("Routing", "Chooses the next hop.")],
        markdown="# Class notes\n\nRouting fundamentals.",
    )
    return ExportDocument(record=record, materials=materials)


def test_markdown_export_contains_bilingual_transcript_and_notes():
    output = MarkdownExporter().export(sample_document())

    assert "# Networks" in output
    assert "Routing chooses the next hop." in output
    assert "路由选择下一跳。" in output
    assert "Routing fundamentals." in output


def test_pdf_export_returns_a_pdf_document_with_lecture_text():
    output = PdfExporter().export(sample_document())

    assert output.startswith(b"%PDF-")
    assert b"Networks" in output
    assert b"Routing chooses the next hop." in output

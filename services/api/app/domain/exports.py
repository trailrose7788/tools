from dataclasses import dataclass
from typing import Protocol

from app.domain.ai import StudyMaterials
from app.domain.records import ClassroomRecord


@dataclass(frozen=True, slots=True)
class ExportDocument:
    record: ClassroomRecord
    materials: StudyMaterials | None = None


class MarkdownExporter(Protocol):
    def export(self, document: ExportDocument) -> str: ...


class PdfExporter(Protocol):
    def export(self, document: ExportDocument) -> bytes: ...

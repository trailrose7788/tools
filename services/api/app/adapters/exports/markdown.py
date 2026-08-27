from app.domain.exports import ExportDocument

class MarkdownExporter:
    def export(self, document: ExportDocument) -> str:
        lines = [f"# {document.record.title}", "", "## Transcript", ""]
        for segment in document.record.segments:
            lines.append(f"- {segment.english}")
            if segment.chinese:
                lines.append(f"  - {segment.chinese}")
        if document.materials:
            lines.extend(["", "## Study notes", "", document.materials.markdown or document.materials.summary])
        return "\n".join(lines) + "\n"

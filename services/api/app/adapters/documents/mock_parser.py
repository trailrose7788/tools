import re

from app.domain.documents import DocumentParser, ParsedDocument, ParsedSection


class MockDocumentParser(DocumentParser):
    def parse(self, filename: str, content_type: str, payload: bytes) -> ParsedDocument:
        source_type = "pdf" if filename.lower().endswith(".pdf") else "pptx"
        decoded = payload.decode("utf-8", errors="ignore")
        sections: list[ParsedSection] = []
        pattern = re.compile(r"\b(PAGE|SLIDE)\s+(\d+)\s*(.*?)(?=\b(?:PAGE|SLIDE)\s+\d+\b|$)", re.DOTALL)
        for match in pattern.finditer(decoded):
            clean = match.group(3).strip()
            if clean:
                location_type = "page" if match.group(1) == "PAGE" else "slide"
                sections.append(ParsedSection(location=f"{location_type}:{match.group(2)}", text=clean))
        if not sections and decoded.strip():
            sections.append(ParsedSection(location="page:1", text=decoded.strip()))
        return ParsedDocument(source_type=source_type, sections=sections)

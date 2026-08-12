from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class ParsedSection:
    location: str
    text: str


@dataclass(frozen=True, slots=True)
class ParsedDocument:
    source_type: str
    sections: list[ParsedSection]


class DocumentParser(Protocol):
    def parse(self, filename: str, content_type: str, payload: bytes) -> ParsedDocument: ...

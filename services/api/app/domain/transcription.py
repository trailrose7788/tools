from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True, slots=True)
class TranscriptSegment:
    start_ms: int
    end_ms: int
    text: str
    language: str = "en"
    confidence: float | None = None
    translation: str | None = None


class Transcriber(Protocol):
    def transcribe(self, audio_path: Path) -> list[TranscriptSegment]: ...


class Translator(Protocol):
    def translate(self, text: str, source_language: str, target_language: str) -> str: ...

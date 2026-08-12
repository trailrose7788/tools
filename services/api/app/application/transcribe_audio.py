from dataclasses import dataclass
from pathlib import Path

from app.domain.transcription import Transcriber, TranscriptSegment


@dataclass(frozen=True, slots=True)
class TranscriptionCommand:
    session_id: str
    chunk_sequence: int
    chunk_start_ms: int
    audio_path: Path


@dataclass(frozen=True, slots=True)
class TranscriptionResult:
    session_id: str
    chunk_sequence: int
    segments: list[TranscriptSegment]


def transcribe_audio(command: TranscriptionCommand, transcriber: Transcriber) -> TranscriptionResult:
    local_segments = transcriber.transcribe(command.audio_path)
    segments = [
        TranscriptSegment(
            start_ms=command.chunk_start_ms + segment.start_ms,
            end_ms=command.chunk_start_ms + segment.end_ms,
            text=segment.text.strip(),
            language=segment.language,
            confidence=segment.confidence,
            translation=segment.translation,
            translation_status=segment.translation_status,
        )
        for segment in local_segments
        if segment.text.strip()
    ]
    return TranscriptionResult(
        session_id=command.session_id,
        chunk_sequence=command.chunk_sequence,
        segments=segments,
    )

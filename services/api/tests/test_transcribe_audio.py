from pathlib import Path

from app.application.transcribe_audio import TranscriptionCommand, transcribe_audio
from app.domain.transcription import TranscriptSegment


class FakeTranscriber:
    def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        assert audio_path.name == "chunk.wav"
        return [
            TranscriptSegment(start_ms=120, end_ms=850, text="  The CAP theorem. "),
            TranscriptSegment(start_ms=900, end_ms=1000, text="  "),
        ]


def test_transcribe_audio_offsets_timestamps_and_discards_empty_segments(tmp_path: Path) -> None:
    audio_path = tmp_path / "chunk.wav"
    audio_path.touch()

    result = transcribe_audio(
        TranscriptionCommand(
            session_id="session-1",
            chunk_sequence=3,
            chunk_start_ms=12_000,
            audio_path=audio_path,
        ),
        FakeTranscriber(),
    )

    assert result.session_id == "session-1"
    assert result.chunk_sequence == 3
    assert result.segments == [TranscriptSegment(start_ms=12_120, end_ms=12_850, text="The CAP theorem.")]

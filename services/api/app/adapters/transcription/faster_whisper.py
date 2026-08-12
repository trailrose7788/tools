from pathlib import Path
from threading import Lock

from app.config import Settings
from app.domain.transcription import TranscriptSegment


class FasterWhisperTranscriber:
    """Lazy local Faster Whisper adapter; model loading happens on first chunk."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model = None
        self._model_lock = Lock()

    def _get_model(self):
        if self._model is None:
            with self._model_lock:
                if self._model is None:
                    from faster_whisper import WhisperModel

                    self._model = WhisperModel(
                        self._settings.whisper_model,
                        device=self._settings.whisper_device,
                        compute_type=self._settings.whisper_compute_type,
                    )
        return self._model

    def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        segments, _ = self._get_model().transcribe(
            str(audio_path),
            language="en",
            task="transcribe",
            beam_size=1,
            vad_filter=True,
        )
        return [
            TranscriptSegment(
                start_ms=round(segment.start * 1000),
                end_ms=round(segment.end * 1000),
                text=segment.text,
                language="en",
                confidence=getattr(segment, "avg_logprob", None),
            )
            for segment in segments
        ]

import re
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
            beam_size=5,
            vad_filter=False,
            condition_on_previous_text=False,
            temperature=0,
        )
        results: list[TranscriptSegment] = []
        previous_text = ""
        for segment in segments:
            text = segment.text.strip()
            no_speech = getattr(segment, "no_speech_prob", 0.0)
            if not text or no_speech >= 0.9:
                continue
            if text.lower().strip(" .,!?") == "you" and no_speech >= 0.45:
                continue
            normalized_text = re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()
            if normalized_text and normalized_text == previous_text:
                continue
            previous_text = normalized_text
            results.append(TranscriptSegment(
                start_ms=round(segment.start * 1000),
                end_ms=round(segment.end * 1000),
                text=text,
                language="en",
                confidence=getattr(segment, "avg_logprob", None),
            ))
        return results

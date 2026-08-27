import sys
import types
from pathlib import Path

from app.adapters.transcription.faster_whisper import FasterWhisperTranscriber
from app.config import Settings


class FakeSegment:
    start = 0.25
    end = 1.5
    text = " Hello world "
    avg_logprob = -0.12


class FakeWhisperModel:
    instances = []
    calls = []

    def __init__(self, model_name, device, compute_type):
        self.__class__.instances.append((model_name, device, compute_type))

    def transcribe(self, audio_path, **kwargs):
        self.__class__.calls.append((audio_path, kwargs))
        return iter([FakeSegment()]), types.SimpleNamespace(language="en")


def test_faster_whisper_loads_once_and_transcribes_english(monkeypatch, tmp_path: Path) -> None:
    FakeWhisperModel.instances.clear()
    FakeWhisperModel.calls.clear()
    monkeypatch.setitem(
        sys.modules,
        "faster_whisper",
        types.SimpleNamespace(WhisperModel=FakeWhisperModel),
    )
    transcriber = FasterWhisperTranscriber(Settings(whisper_model="base.en", whisper_device="cpu", whisper_compute_type="int8"))
    audio_path = tmp_path / "chunk.wav"
    audio_path.touch()

    first = transcriber.transcribe(audio_path)
    second = transcriber.transcribe(audio_path)

    assert FakeWhisperModel.instances == [("base.en", "cpu", "int8")]
    assert len(FakeWhisperModel.calls) == 2
    assert FakeWhisperModel.calls[0][1] == {
        "language": "en",
        "task": "transcribe",
        "beam_size": 5,
        "vad_filter": False,
        "condition_on_previous_text": False,
        "temperature": 0,
    }
    assert first == second
    assert first[0].start_ms == 250
    assert first[0].end_ms == 1500
    assert first[0].text == "Hello world"


def test_faster_whisper_removes_consecutive_duplicate_hallucinations(monkeypatch, tmp_path: Path) -> None:
    class RepeatingWhisperModel(FakeWhisperModel):
        def transcribe(self, audio_path, **kwargs):
            segments = [
                types.SimpleNamespace(start=0.0, end=0.8, text=" All right.", avg_logprob=-0.2, no_speech_prob=0.1),
                types.SimpleNamespace(start=0.9, end=1.7, text="All right!", avg_logprob=-0.3, no_speech_prob=0.1),
                types.SimpleNamespace(start=1.8, end=3.0, text="A new sentence.", avg_logprob=-0.2, no_speech_prob=0.1),
            ]
            return iter(segments), types.SimpleNamespace(language="en")

    monkeypatch.setitem(
        sys.modules,
        "faster_whisper",
        types.SimpleNamespace(WhisperModel=RepeatingWhisperModel),
    )
    audio_path = tmp_path / "chunk.wav"
    audio_path.touch()

    result = FasterWhisperTranscriber(Settings()).transcribe(audio_path)

    assert [segment.text for segment in result] == ["All right.", "A new sentence."]

from io import BytesIO
from wave import Wave_write

import pytest
from httpx import ASGITransport, AsyncClient

from app.adapters.http.transcription import get_transcriber, get_translator
from app.domain.transcription import TranscriptSegment
from app.main import app


def wav_bytes(duration_frames: int = 160) -> bytes:
    buffer = BytesIO()
    writer: Wave_write = __import__("wave").open(buffer, "wb")
    writer.setnchannels(1)
    writer.setsampwidth(2)
    writer.setframerate(16_000)
    writer.writeframes(b"\x00\x00" * duration_frames)
    writer.close()
    return buffer.getvalue()


class FakeTranscriber:
    calls = 0

    def transcribe(self, audio_path):
        self.__class__.calls += 1
        assert audio_path.suffix == ".wav"
        return [TranscriptSegment(start_ms=0, end_ms=700, text="Hello from class.")]


class FakeTranslator:
    def translate(self, text, source_language, target_language):
        return "课堂上的问候。"


@pytest.fixture(autouse=True)
def reset_api_dependencies():
    FakeTranscriber.calls = 0
    try:
        yield
    finally:
        app.dependency_overrides.clear()


async def request_transcription(payload: bytes, **fields: str):
    app.dependency_overrides[get_transcriber] = lambda: FakeTranscriber()
    app.dependency_overrides[get_translator] = lambda: FakeTranslator()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.post(
            "/api/v1/transcriptions",
            data={
                "sessionId": fields.get("sessionId", "session-1"),
                "chunkSequence": fields.get("chunkSequence", "0"),
                "chunkStartMs": fields.get("chunkStartMs", "4000"),
            },
            files={"audio": ("chunk.wav", payload, "audio/wav")},
        )


async def test_transcription_endpoint_returns_offset_timestamped_segments() -> None:
    response = await request_transcription(wav_bytes())

    assert response.status_code == 200
    assert response.json() == {
        "sessionId": "session-1",
        "chunkSequence": 0,
        "segments": [
            {
                "startMs": 4000,
                "endMs": 4700,
                "text": "Hello from class.",
                "language": "en",
                "confidence": None,
                "translation": "课堂上的问候。",
                "translationStatus": "completed",
            }
        ],
    }
    assert FakeTranscriber.calls == 1


async def test_transcription_endpoint_rejects_non_wav_payload() -> None:
    response = await request_transcription(b"not a wav")

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_AUDIO"
    assert FakeTranscriber.calls == 0


class FailingTranslator:
    def translate(self, text, source_language, target_language):
        raise RuntimeError("provider unavailable")


async def test_transcription_endpoint_preserves_english_when_translation_fails() -> None:
    app.dependency_overrides[get_transcriber] = lambda: FakeTranscriber()
    app.dependency_overrides[get_translator] = lambda: FailingTranslator()
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/transcriptions",
                data={"sessionId": "session-1", "chunkSequence": "0", "chunkStartMs": "0"},
                files={"audio": ("chunk.wav", wav_bytes(), "audio/wav")},
            )
        assert response.status_code == 200
        assert response.json()["segments"][0]["text"] == "Hello from class."
        assert response.json()["segments"][0]["translationStatus"] == "failed"
    finally:
        app.dependency_overrides.clear()


async def test_transcription_endpoint_rejects_wav_without_audio_frames() -> None:
    response = await request_transcription(wav_bytes(duration_frames=0))

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_AUDIO"
    assert FakeTranscriber.calls == 0


async def test_transcription_endpoint_rejects_truncated_wav() -> None:
    response = await request_transcription(wav_bytes()[:-10])

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_AUDIO"
    assert FakeTranscriber.calls == 0


async def test_transcription_endpoint_rejects_negative_chunk_sequence() -> None:
    response = await request_transcription(wav_bytes(), chunkSequence="-1")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert FakeTranscriber.calls == 0

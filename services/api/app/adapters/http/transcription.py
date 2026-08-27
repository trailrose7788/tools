import asyncio
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated
from uuid import uuid4
from wave import Error as WaveError
from wave import open as open_wave

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, ConfigDict, Field

from app.adapters.transcription.faster_whisper import FasterWhisperTranscriber
from app.adapters.translation.llm import LocalOfflineTranslator, OpenAICompatibleTranslator
from app.application.transcribe_audio import TranscriptionCommand, transcribe_audio
from app.application.translate_segments import translate_segments
from app.config import Settings, get_settings
from app.domain.transcription import Transcriber, Translator

router = APIRouter(tags=["transcription"])


class TranscriptSegmentResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    start_ms: int = Field(alias="startMs")
    end_ms: int = Field(alias="endMs")
    text: str
    language: str
    confidence: float | None
    translation: str | None = None
    translation_status: str = Field(default="pending", alias="translationStatus")


class TranscriptionResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    session_id: str = Field(alias="sessionId")
    chunk_sequence: int = Field(alias="chunkSequence")
    segments: list[TranscriptSegmentResponse]


@lru_cache
def _default_transcriber() -> Transcriber:
    return FasterWhisperTranscriber(get_settings())


def get_transcriber() -> Transcriber:
    return _default_transcriber()


@lru_cache
def _default_translator() -> Translator:
    settings = get_settings()
    return (
        OpenAICompatibleTranslator(settings)
        if settings.openai_api_key
        else LocalOfflineTranslator(settings.translation_model_path)
    )


def get_translator() -> Translator:
    return _default_translator()


def _is_nonempty_pcm_wav(payload: bytes) -> bool:
    try:
        with open_wave(BytesIO(payload), "rb") as wav_file:
            frame_count = wav_file.getnframes()
            expected_bytes = frame_count * wav_file.getnchannels() * wav_file.getsampwidth()
            frames = wav_file.readframes(frame_count)
    except (EOFError, WaveError):
        return False

    return frame_count > 0 and len(frames) == expected_bytes


@router.post(
    "/transcriptions",
    response_model=TranscriptionResponse,
    summary="Transcribe one temporary WAV chunk",
)
async def create_transcription(
    session_id: Annotated[str, Form(min_length=1, max_length=128, alias="sessionId")],
    chunk_sequence: Annotated[int, Form(ge=0, alias="chunkSequence")],
    chunk_start_ms: Annotated[int, Form(ge=0, alias="chunkStartMs")],
    audio: Annotated[UploadFile, File(...)],
    settings: Settings = Depends(get_settings),
    transcriber: Transcriber = Depends(get_transcriber),
    translator: Translator = Depends(get_translator),
) -> TranscriptionResponse:
    content_type = (audio.content_type or "").lower()
    if content_type not in {"audio/wav", "audio/x-wav", "audio/wave"}:
        raise HTTPException(
            status_code=415,
            detail={"code": "UNSUPPORTED_AUDIO", "message": "Only WAV audio is supported."},
        )

    payload = await audio.read(settings.audio_max_chunk_bytes + 1)
    if len(payload) > settings.audio_max_chunk_bytes:
        raise HTTPException(
            status_code=413,
            detail={"code": "AUDIO_TOO_LARGE", "message": "Audio chunk exceeds the size limit."},
        )
    if not _is_nonempty_pcm_wav(payload):
        raise HTTPException(
            status_code=415,
            detail={
                "code": "UNSUPPORTED_AUDIO",
                "message": "Upload must be a complete PCM WAV file containing audio frames.",
            },
        )

    temporary_path: Path | None = None
    try:
        with NamedTemporaryFile(prefix=f"lectureai-{uuid4().hex}-", suffix=".wav", delete=False) as temp:
            temp.write(payload)
            temporary_path = Path(temp.name)

        result = await asyncio.to_thread(
            transcribe_audio,
            TranscriptionCommand(
                session_id=session_id,
                chunk_sequence=chunk_sequence,
                chunk_start_ms=chunk_start_ms,
                audio_path=temporary_path,
            ),
            transcriber,
        )
        try:
            translated_segments = await asyncio.to_thread(translate_segments, result.segments, translator)
            result = result.__class__(
                session_id=result.session_id,
                chunk_sequence=result.chunk_sequence,
                segments=translated_segments,
            )
        except Exception:
            result = result.__class__(
                session_id=result.session_id,
                chunk_sequence=result.chunk_sequence,
                segments=[
                    segment.__class__(
                        start_ms=segment.start_ms,
                        end_ms=segment.end_ms,
                        text=segment.text,
                        language=segment.language,
                        confidence=segment.confidence,
                        translation=segment.translation,
                        translation_status="failed",
                    )
                    for segment in result.segments
                ],
            )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail={"code": "TRANSCRIPTION_FAILED", "message": "Audio transcription failed."},
        ) from exc
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    return TranscriptionResponse(
        sessionId=result.session_id,
        chunkSequence=result.chunk_sequence,
        segments=[TranscriptSegmentResponse.model_validate(segment, from_attributes=True) for segment in result.segments],
    )

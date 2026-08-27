from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict

from app.application.health import get_health
from app.config import Settings, get_settings

router = APIRouter(tags=["system"])


class HealthResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: str
    service: str
    version: str


def _check_data_path(settings: Settings) -> bool:
    path = Path(settings.database_url.removeprefix("sqlite:///" )).resolve().parent
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".ready"
        probe.touch(exist_ok=True)
        probe.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def _check_translation_model(settings: Settings) -> bool:
    if settings.openai_api_key:
        return True
    model_path = Path(settings.translation_model_path).expanduser().resolve()
    return (model_path / "model" / "model.bin").is_file() and (model_path / "sentencepiece.model").is_file()


@router.get("/health", response_model=HealthResponse, summary="Check API availability")
def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    result = get_health(settings)
    return HealthResponse(status=result.status, service=result.service, version=result.version)


@router.get("/ready", response_model=HealthResponse, summary="Check API readiness")
def readiness(settings: Settings = Depends(get_settings)) -> HealthResponse:
    if not _check_data_path(settings):
        raise HTTPException(status_code=503, detail={"code": "NOT_READY", "message": "Data path is not writable."})
    if not _check_translation_model(settings):
        raise HTTPException(
            status_code=503,
            detail={"code": "NOT_READY", "message": "Offline translation model is unavailable."},
        )
    result = get_health(settings)
    return HealthResponse(status="ready", service=result.service, version=result.version)

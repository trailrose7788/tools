from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict

from app.application.health import get_health
from app.config import Settings, get_settings

router = APIRouter(tags=["system"])


class HealthResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: str
    service: str
    version: str


@router.get("/health", response_model=HealthResponse, summary="Check API availability")
def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    result = get_health(settings)
    return HealthResponse(status=result.status, service=result.service, version=result.version)

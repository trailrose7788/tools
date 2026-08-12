from app.config import Settings
from app.domain.health import HealthStatus


def get_health(settings: Settings) -> HealthStatus:
    return HealthStatus(status="ok", service="lectureai-api", version=settings.api_version)

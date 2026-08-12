from app.adapters.ai.mock_service import MockAIService
from app.adapters.ai.openai_compatible import OpenAICompatibleAIService
from app.config import Settings
from app.domain.ai import AIService


def build_ai_service(settings: Settings) -> AIService:
    if settings.ai_provider == "openai":
        return OpenAICompatibleAIService(settings)
    return MockAIService()

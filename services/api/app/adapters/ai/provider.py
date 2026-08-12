from app.adapters.ai.mock_embeddings import MockEmbedder
from app.adapters.ai.mock_service import MockAIService
from app.adapters.ai.openai_compatible import OpenAICompatibleAIService
from app.adapters.ai.openai_embeddings import OpenAICompatibleEmbedder
from app.config import Settings
from app.domain.ai import AIService


def build_ai_service(settings: Settings) -> AIService:
    if settings.ai_provider == "openai":
        return OpenAICompatibleAIService(settings)
    return MockAIService()


def build_embedder(settings: Settings):
    if settings.embedding_provider == "openai":
        return OpenAICompatibleEmbedder(settings)
    return MockEmbedder(dimension=settings.embedding_dimension)

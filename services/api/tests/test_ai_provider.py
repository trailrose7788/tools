from urllib.error import URLError

import pytest

from app.adapters.ai.mock_service import MockAIService
from app.adapters.ai.openai_compatible import OpenAICompatibleAIService
from app.adapters.ai.provider import build_ai_service
from app.config import Settings


def test_provider_defaults_to_offline_mock():
    assert isinstance(build_ai_service(Settings()), MockAIService)


def test_openai_provider_requires_explicit_key():
    with pytest.raises(ValueError, match="API key"):
        OpenAICompatibleAIService(Settings(ai_provider="openai"))


def test_openai_provider_rejects_network_errors(monkeypatch):
    service = OpenAICompatibleAIService(Settings(ai_provider="openai", openai_api_key="test-key"))
    monkeypatch.setattr(
        "app.adapters.ai.openai_compatible.urlopen",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(URLError("offline")),
    )

    with pytest.raises(RuntimeError, match="request failed"):
        service.generate_study_materials("Routing chooses the next hop.")

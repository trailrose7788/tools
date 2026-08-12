from urllib.error import URLError

import pytest

from app.adapters.ai.mock_embeddings import MockEmbedder
from app.adapters.ai.openai_embeddings import OpenAICompatibleEmbedder
from app.adapters.ai.provider import build_embedder
from app.config import Settings


def test_embedding_provider_defaults_to_mock():
    assert isinstance(build_embedder(Settings()), MockEmbedder)


def test_openai_embedding_requires_key():
    with pytest.raises(ValueError, match="API key"):
        OpenAICompatibleEmbedder(Settings(embedding_provider="openai"))


def test_openai_embedding_redacts_network_failure(monkeypatch):
    embedder = OpenAICompatibleEmbedder(Settings(embedding_provider="openai", openai_api_key="secret"))
    monkeypatch.setattr(
        "app.adapters.ai.openai_embeddings.urlopen",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(URLError("secret")),
    )

    with pytest.raises(RuntimeError, match="Embedding provider request failed") as error:
        embedder.embed("routing")
    assert "secret" not in str(error.value)

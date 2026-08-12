import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.config import Settings
from app.domain.vector import Embedder


class OpenAICompatibleEmbedder(Embedder):
    def __init__(self, settings: Settings):
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key is not configured")
        self._settings = settings

    def embed(self, text: str) -> list[float]:
        request = Request(
            f"{self._settings.openai_base_url.rstrip('/')}/embeddings",
            data=json.dumps({"model": self._settings.embedding_model, "input": text}).encode(),
            headers={"Authorization": f"Bearer {self._settings.openai_api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self._settings.translation_timeout_seconds) as response:
                payload = json.load(response)
        except (HTTPError, URLError, TimeoutError) as error:
            raise RuntimeError("Embedding provider request failed") from error
        try:
            vector = payload["data"][0]["embedding"]
        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError("Embedding provider returned an invalid response") from error
        if not isinstance(vector, list) or not vector or not all(isinstance(value, (int, float)) for value in vector):
            raise RuntimeError("Embedding provider returned an invalid vector")
        return [float(value) for value in vector]

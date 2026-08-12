import json
from urllib.request import Request, urlopen

from app.config import Settings


class LocalDevelopmentTranslator:
    def translate(self, text: str, source_language: str, target_language: str) -> str:
        return "[中文翻译待配置] " + text


class OpenAICompatibleTranslator:
    def __init__(self, settings: Settings):
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key is not configured")
        self._settings = settings

    def translate(self, text: str, source_language: str, target_language: str) -> str:
        body = json.dumps(
            {
                "model": self._settings.openai_model,
                "messages": [
                    {
                        "role": "system",
                        "content": ("Translate the user's classroom sentence into Simplified Chinese. Return only the translation."),
                    },
                    {"role": "user", "content": text},
                ],
                "temperature": 0,
            }
        ).encode()
        request = Request(
            f"{self._settings.openai_base_url.rstrip('/')}/chat/completions",
            data=body,
            headers={
                "Authorization": f"Bearer {self._settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urlopen(request, timeout=self._settings.translation_timeout_seconds) as response:
            payload = json.load(response)
        return payload["choices"][0]["message"]["content"].strip()

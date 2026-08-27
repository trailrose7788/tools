import json
from pathlib import Path
from threading import Lock
from urllib.request import Request, urlopen

from app.config import Settings


class LocalOfflineTranslator:
    """Lazy English-to-Chinese translator backed by an Argos CTranslate2 model."""

    def __init__(self, model_path: str | Path) -> None:
        self._model_path = Path(model_path).expanduser().resolve()
        self._translator = None
        self._tokenizer = None
        self._load_lock = Lock()
        self._translate_lock = Lock()

    def _load(self):
        if self._translator is None or self._tokenizer is None:
            with self._load_lock:
                if self._translator is None or self._tokenizer is None:
                    import ctranslate2
                    import sentencepiece as spm

                    model_dir = self._model_path / "model"
                    tokenizer_path = self._model_path / "sentencepiece.model"
                    if not model_dir.is_dir() or not tokenizer_path.is_file():
                        raise RuntimeError(f"Offline translation model is incomplete: {self._model_path}")

                    tokenizer = spm.SentencePieceProcessor()
                    # SentencePiece cannot open non-ASCII paths reliably on Windows.
                    tokenizer.LoadFromSerializedProto(tokenizer_path.read_bytes())
                    self._translator = ctranslate2.Translator(
                        str(model_dir),
                        device="cpu",
                        compute_type="int8",
                    )
                    self._tokenizer = tokenizer
        return self._translator, self._tokenizer

    def translate(self, text: str, source_language: str, target_language: str) -> str:
        if target_language.lower() not in {"zh", "zh-cn", "zh-hans"}:
            return text
        if source_language.lower() not in {"en", "eng", "english"}:
            raise ValueError(f"Unsupported source language: {source_language}")

        translator, tokenizer = self._load()
        source_tokens = tokenizer.encode(text.strip(), out_type=str)
        if not source_tokens:
            return ""

        with self._translate_lock:
            batch = translator.translate_batch(
                [source_tokens],
                beam_size=4,
                replace_unknowns=True,
            )
        if not batch or not batch[0].hypotheses:
            raise RuntimeError("Offline translation returned no result")

        translated = tokenizer.decode_pieces(batch[0].hypotheses[0])
        translated = translated.replace("▁", " ").replace("_", " ").strip()
        if not translated:
            raise RuntimeError("Offline translation returned an empty result")
        return translated


class OpenAICompatibleTranslator:
    def __init__(self, settings: Settings) -> None:
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key is not configured")
        self._settings = settings

    def translate(self, text: str, source_language: str, target_language: str) -> str:
        body = json.dumps(
            {
                "model": self._settings.openai_model,
                "messages": [
                    {"role": "system", "content": "Translate into Simplified Chinese. Return only the translation."},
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
        )
        with urlopen(request, timeout=self._settings.translation_timeout_seconds) as response:
            return json.load(response)["choices"][0]["message"]["content"].strip()

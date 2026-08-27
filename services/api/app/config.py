from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LectureAI API"
    environment: str = "development"
    api_version: str = "0.1.0"
    default_language: str = "zh-CN"
    database_url: str = "sqlite:///./data/lectureai.db"
    chroma_path: str = "./data/chroma"
    whisper_model: str = "base.en"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    translation_model_path: str = "../../../tools/translation-models/translate-en_zh-1_9"
    audio_max_chunk_bytes: int = 2 * 1024 * 1024
    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-5.4-mini"
    ai_provider: str = "mock"
    embedding_provider: str = "mock"
    embedding_model: str = "text-embedding-3-small"
    embedding_dimension: int = 1536
    translation_timeout_seconds: float = 15.0
    cors_origins: str = "http://127.0.0.1:1420,http://localhost:1420,tauri://localhost,http://tauri.localhost"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="LECTUREAI_",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LectureAI API"
    environment: str = "development"
    api_version: str = "0.1.0"
    database_url: str = "sqlite:///./data/lectureai.db"
    chroma_path: str = "./data/chroma"
    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-5.4-mini"
    cors_origins: str = (
        "http://127.0.0.1:1420,http://localhost:1420,"
        "tauri://localhost,http://tauri.localhost"
    )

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

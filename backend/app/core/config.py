from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Mood Curator API"
    app_env: str = "local"
    app_debug: bool = True
    database_url: str = "postgresql+psycopg://tndka:qwert12345@localhost:5432/mydb"
    analysis_mode: str = "mock"
    upload_dir: Path = Path("uploads")
    max_upload_mb: int = Field(default=10, ge=1, le=50)
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    generic_ai_api_url: str | None = None
    generic_ai_api_key: str | None = None
    generic_ai_timeout_seconds: int = 45

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @field_validator("analysis_mode")
    @classmethod
    def validate_analysis_mode(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized not in {"mock", "external"}:
            raise ValueError("ANALYSIS_MODE must be 'mock' or 'external'.")
        return normalized

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()

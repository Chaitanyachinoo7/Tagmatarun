from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8-sig",  # strips BOM if present
        extra="ignore",
    )

    jwt_secret: str = "dev-secret-change"
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 1440

    database_url: str = "sqlite+aiosqlite:///./data/app.sqlite3"

    cache_backend: str = "sqlite"
    redis_url: str | None = None

    media_dir: str = "./media"

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"


settings = Settings()


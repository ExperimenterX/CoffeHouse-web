from pathlib import Path
from zoneinfo import ZoneInfo

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env", extra="ignore"
    )

    DATABASE_URL: str
    JWT_SECRET: str = Field(min_length=32)
    JWT_EXPIRE_MINUTES: int = 480
    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    SHOP_TIMEZONE: str = "America/Chicago"
    CORS_ORIGINS: str = "http://localhost:5173"

    @field_validator("DATABASE_URL")
    @classmethod
    def use_supported_scheme(cls, url: str) -> str:
        # Some hosts hand out postgres:// URLs, which SQLAlchemy rejects.
        return url.replace("postgres://", "postgresql://", 1) if url.startswith("postgres://") else url

    @field_validator("SHOP_TIMEZONE")
    @classmethod
    def known_timezone(cls, name: str) -> str:
        ZoneInfo(name)
        return name

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()

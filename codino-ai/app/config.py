"""Application settings loaded from ``CODINO_*`` environment variables."""
from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration.

    Every field maps to an environment variable with the ``CODINO_`` prefix,
    for example ``ai_api_key`` -> ``CODINO_AI_API_KEY``.
    """

    model_config = SettingsConfigDict(
        env_prefix="CODINO_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    ai_base_url: str = "https://api.openai.com/v1"
    ai_api_key: str = ""
    ai_model: str = ""
    ai_timeout: float = Field(default=60.0, gt=0, le=600)
    ai_max_tokens: int = Field(default=800, gt=0, le=8192)
    ai_temperature: float = Field(default=0.4, ge=0, le=2)
    cors_origins: str = "http://127.0.0.1:5000,http://localhost:5000,null"
    client_token: str = ""
    rate_limit_requests: int = Field(default=30, gt=0, le=10000)
    rate_limit_window: int = Field(default=60, gt=0, le=86400)
    trust_proxy: bool = False
    log_level: str = "INFO"

    @field_validator("ai_base_url")
    @classmethod
    def _clean_base_url(cls, value: str) -> str:
        value = value.strip().rstrip("/")
        return value or "https://api.openai.com/v1"

    @field_validator("ai_api_key", "ai_model", "client_token")
    @classmethod
    def _strip_secret(cls, value: str) -> str:
        return value.strip()

    @field_validator("log_level")
    @classmethod
    def _clean_log_level(cls, value: str) -> str:
        return value.strip().upper() or "INFO"

    @property
    def ai_enabled(self) -> bool:
        """The assistant is available only when both key and model are set."""
        return bool(self.ai_api_key and self.ai_model)

    @property
    def cors_origin_list(self) -> list[str]:
        origins = [item.strip() for item in self.cors_origins.split(",") if item.strip()]
        return origins or ["http://127.0.0.1:5000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()

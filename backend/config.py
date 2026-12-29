"""Конфигурация приложения studyflow."""

from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Проверить конфигурацию до открытия БД (FR-002)."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8-sig", extra="ignore", hide_input_in_errors=True
    )
    app_env: Literal["development", "production"] = "development"
    secret_key: SecretStr = SecretStr("")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    database_url: str = Field("sqlite:///./studyflow-lr8.db", pattern=r"^sqlite:///[^:].*")
    api_prefix: str = Field("/api", pattern=r"^(/[A-Za-z0-9_-]+)+$")
    cors_origins: str = "http://127.0.0.1:5178,http://localhost:5178"

    @model_validator(mode="after")
    def require_secret(self) -> "Settings":
        """Исключить запуск production с пустым или демонстрационным ключом."""
        key = self.secret_key.get_secret_value().strip()
        if self.app_env == "production" and key in {"", "change-me"}:
            raise ValueError("SECRET_KEY обязателен в production. Задайте собственный ключ.")
        return self


settings = Settings()

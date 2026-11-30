"""Конфигурация приложения studyflow."""

from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class Settings:
    """Настройки, читаемые из переменных окружения."""

    database_url: str = getenv("DATABASE_URL", "sqlite:///./studyflow.db")
    secret_key: str = getenv("SECRET_KEY", "change-me-in-development")
    log_level: str = getenv("LOG_LEVEL", "INFO")


settings = Settings()

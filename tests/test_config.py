"""Проверки окружения перед развёртыванием (FR-002)."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.config import Settings


@pytest.mark.parametrize("value", ["", "  ", "change-me"])
def test_missing_secret(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    """Отклонить пустой ключ и пример из методички в production."""
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", value)
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        Settings(_env_file=None)


def test_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Проверить приоритет окружения над файлом и сокрытие ключа."""
    path = tmp_path / ".env"
    path.write_text("APP_ENV=production\nLOG_LEVEL=BAD\n", encoding="utf-8")
    monkeypatch.setenv("SECRET_KEY", "example-test-only")
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    with pytest.raises(ValidationError, match="log_level") as error:
        Settings(_env_file=path)
    monkeypatch.setenv("LOG_LEVEL", "ERROR")
    config = Settings(_env_file=path)
    assert config.log_level == "ERROR"
    assert "example-test-only" not in repr(config) + str(error.value)

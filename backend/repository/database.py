"""Подключение SQLite и время жизни сессии."""

from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from sqlite3 import Connection, connect

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from backend.config import settings
from backend.models import Base


def enable_keys(connection: Connection, _record: object) -> None:
    """Запретить висячие ссылки на курсы (FR-004)."""
    if isinstance(connection, Connection):
        connection.execute("PRAGMA foreign_keys=ON")
        connection.create_function("fold", 1, str.casefold, deterministic=True)


def make_engine(url: str) -> Engine:
    """Настроить SQLite одинаково для приложения и тестов (FR-003, FR-008)."""
    instance = create_engine(
        url, connect_args={"check_same_thread": False}, hide_parameters=True, poolclass=NullPool
    )
    event.listen(instance, "connect", enable_keys)
    return instance


engine = make_engine(settings.database_url)


def check_database() -> None:
    """Проверить обе таблицы без создания пустой БД при потере файла (FR-002)."""
    uri = Path(engine.url.database).resolve().as_uri() + "?mode=ro"
    with closing(connect(uri, uri=True, timeout=1)) as connection:
        connection.execute("SELECT id FROM courses LIMIT 0")
        connection.execute("SELECT id FROM tasks LIMIT 0")


def initialize() -> None:
    """Создать недостающие таблицы при запуске."""
    Base.metadata.create_all(engine)


def session() -> Iterator[Session]:
    """Закрыть сессию после запроса и откатить незавершённую транзакцию."""
    with Session(engine, expire_on_commit=False) as db:
        yield db

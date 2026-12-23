"""Подключение SQLite и время жизни сессии."""

from collections.abc import Iterator
from sqlite3 import Connection

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session

from backend.config import settings
from backend.models import Base

engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})


@event.listens_for(Engine, "connect")
def enable_keys(connection: Connection, _record: object) -> None:
    """Запретить висячие ссылки на курсы (FR-004)."""
    if isinstance(connection, Connection):
        connection.execute("PRAGMA foreign_keys=ON")
        connection.create_function("fold", 1, str.casefold, deterministic=True)


def initialize() -> None:
    """Создать недостающие таблицы при запуске."""
    Base.metadata.create_all(engine)


def session() -> Iterator[Session]:
    """Закрыть сессию после запроса и откатить незавершённую транзакцию."""
    with Session(engine, expire_on_commit=False) as db:
        yield db

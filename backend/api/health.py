"""Проверки состояния процесса и хранилища (FR-002)."""

from datetime import datetime, timezone
from sqlite3 import Error
from time import monotonic
from typing import Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel, ConfigDict, Field

from backend.repository.database import check_database
from backend.services.planner import Problem

router = APIRouter(prefix="/health")
started = monotonic()


class Health(BaseModel):
    """Состояние процесса независимо от доступности БД."""

    model_config = ConfigDict(extra="forbid")
    status: Literal["ok"]
    version: str
    uptime_seconds: int = Field(ge=0)
    timestamp: datetime


class Ready(BaseModel):
    """Успешная проверка хранилища."""

    model_config = ConfigDict(extra="forbid")
    status: Literal["ready"]


@router.get("")
def health(request: Request) -> Health:
    """Проверить работу процесса без обращения к БД (FR-002)."""
    return Health(
        status="ok",
        version=request.app.version,
        uptime_seconds=int(monotonic() - started),
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/ready")
def readiness(request: Request) -> Ready:
    """Проверить доступ к данным, вернуть 503 при отказе (FR-002)."""
    try:
        check_database()
    except (Error, OSError) as error:
        request.state.failure = error
        raise Problem(503, "database_unavailable", "База данных недоступна") from error
    return Ready(status="ready")

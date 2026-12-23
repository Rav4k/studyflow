"""Контракты обмена (FR-001–006)."""

from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    StrictBool,
    StringConstraints,
    field_validator,
)


class Schema(BaseModel):
    """Отклонить неизвестные поля и разрешить чтение атрибутов ORM."""

    model_config = ConfigDict(extra="forbid", from_attributes=True)


class CourseCreate(Schema):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class CourseOut(CourseCreate):
    id: UUID


class TaskCreate(Schema):
    course_id: UUID
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    due_at: AwareDatetime

    @field_validator("due_at", mode="before")
    @classmethod
    def check_time(cls, value: object) -> object:
        """Принять ISO 8601 с нулевыми секундами и явной зоной (FR-004)."""
        import re

        if not isinstance(value, str) or not re.fullmatch(
            r"\d{4}-\d\d-\d\dT\d\d:\d\d:00(Z|[+-]\d\d:\d\d)", value
        ):
            raise ValueError("Укажи срок с точностью до минуты")
        return value


class TaskUpdate(Schema):
    done: StrictBool


class TaskOut(TaskUpdate):
    id: UUID
    course_id: UUID
    title: str
    due_at: datetime

    @field_validator("due_at")
    @classmethod
    def utc(cls, value: datetime) -> datetime:
        """Восстановить зону времени после чтения SQLite."""
        return value.replace(tzinfo=timezone.utc)


class Summary(Schema):
    total: int
    completed: int
    overdue: int
    today: int

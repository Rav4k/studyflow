"""Входные и выходные схемы Studyflow."""

import re
from datetime import datetime, timezone
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StrictBool,
    StringConstraints,
    field_validator,
    model_validator,
)


class Schema(BaseModel):
    """Отклонить неизвестные поля и разрешить чтение атрибутов ORM."""

    model_config = ConfigDict(extra="forbid", from_attributes=True)


def _minute(value: object) -> object:
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d\d-\d\dT\d\d:\d\d:00(Z|[+-]\d\d:\d\d)", value
    ):
        raise ValueError("Укажи срок с точностью до минуты")
    return value


def _utc(value: datetime) -> datetime:
    try:
        return value.astimezone(timezone.utc)
    except OverflowError as error:
        raise ValueError("Срок вне диапазона") from error


Title = Annotated[
    str,
    StringConstraints(strip_whitespace=True, pattern=r"^[^\x00]+$", min_length=1, max_length=200),
]
Deadline = Annotated[AwareDatetime, BeforeValidator(_minute), AfterValidator(_utc)]


class CourseCreate(Schema):
    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, pattern=r"^[^\x00]+$", min_length=1, max_length=60
        ),
    ]


class CourseOut(CourseCreate):
    id: UUID


class TaskCreate(Schema):
    """Создать задачу с необязательным сроком (FR-004)."""

    course_id: UUID
    title: Title
    due_at: Deadline | None = None


class TaskUpdate(Schema):
    """Отличить пропущенный ключ от снятия срока (FR-005, FR-007)."""

    course_id: UUID | None = None
    title: Title | None = None
    due_at: Deadline | None = None
    done: StrictBool | None = None

    @model_validator(mode="before")
    @classmethod
    def check_fields(cls, values: object) -> object:
        """Разрешить null только для срока и отклонить пустую правку."""
        if isinstance(values, dict) and (
            not values or any(k != "due_at" and v is None for k, v in values.items())
        ):
            raise ValueError("Укажи изменяемые поля")
        return values


class TaskOut(Schema):
    id: UUID
    course_id: UUID
    title: str
    due_at: datetime | None
    done: bool

    @field_validator("due_at")
    @classmethod
    def utc(cls, value: datetime | None) -> datetime | None:
        """Восстановить зону времени после чтения SQLite."""
        return value.replace(tzinfo=timezone.utc) if value else None


class Summary(Schema):
    total: int
    completed: int
    overdue: int
    today: int


class TaskFilter(Schema):
    """Проверить фильтры и размер страницы (FR-001, FR-008)."""

    course_id: UUID | None = None
    status: Literal["open", "done", "overdue", "upcoming"] | None = None
    done: Literal["true", "false"] | None = None
    q: str = Field(default="", max_length=200)
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

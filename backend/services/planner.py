"""Правила студенческого трекера."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models import Course, Task
from backend.repository import queries
from backend.schemas import CourseCreate, TaskCreate, TaskFilter, TaskUpdate


class Problem(Exception):
    """Ошибка приложения, которую можно показать студенту."""

    def __init__(self, status: int, code: str, detail: str) -> None:
        """Передать причину отказа в HTTP-слой (FR-001, FR-003, FR-004, FR-010)."""
        self.status, self.code, self.detail = status, code, detail
        super().__init__(detail)


def require_course(db: Session, key: UUID | None) -> None:
    """Отличить неизвестный курс от пустого (FR-001, FR-004, FR-006)."""
    if key is not None and queries.course(db, key) is None:
        raise Problem(404, "course_not_found", "Курс не найден")


def add_course(db: Session, data: CourseCreate) -> Course:
    """Создать курс с уникальным именем (FR-003)."""
    item = Course(name=data.name)
    try:
        with db.begin():
            queries.insert(db, item)
    except IntegrityError as error:
        if "UNIQUE constraint failed: courses.name" not in str(error.orig):
            raise
        raise Problem(409, "course_exists", "Такой курс уже есть") from error
    return item


def courses(db: Session, limit: int, offset: int) -> tuple[list[Course], int]:
    """Получить страницу курсов (FR-003)."""
    with db.begin():
        return queries.courses(db, limit, offset)


def _values(data: TaskCreate | TaskUpdate) -> dict:
    """Сохранить только переданные поля и подготовить срок UTC для SQLite (FR-004, FR-007)."""
    values = data.model_dump(exclude_unset=True)
    if values.get("due_at"):
        values["due_at"] = values["due_at"].replace(tzinfo=None)
    return values


def add_task(db: Session, data: TaskCreate) -> Task:
    """Создать задачу в существующем курсе (FR-004)."""
    with db.begin():
        require_course(db, data.course_id)
        item = Task(**_values(data))
        queries.insert(db, item)
    return item


def tasks(db: Session, filters: TaskFilter) -> tuple[list[Task], int]:
    """Согласовать фильтры ЛР6 и ЛР7 (FR-001, FR-008)."""
    flag = None if filters.done is None else filters.done == "true"
    if filters.status:
        expected = filters.status == "done"
        if flag is not None and flag != expected:
            raise Problem(422, "validation_failed", "status: фильтры противоречат друг другу")
        flag = expected
    with db.begin():
        require_course(db, filters.course_id)
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        return queries.tasks(db, filters, flag, now)


def _require_task(db: Session, key: UUID) -> Task:
    """Вернуть задачу или сообщить о её отсутствии (FR-005, FR-007, FR-010, FR-011)."""
    item = queries.task(db, key)
    if item is None:
        raise Problem(404, "task_not_found", "Задача не найдена")
    return item


def get_task(db: Session, key: UUID) -> Task:
    """Прочитать одну задачу (FR-010)."""
    with db.begin():
        return _require_task(db, key)


def update_task(db: Session, key: UUID, data: TaskUpdate) -> Task:
    """Изменить только переданные поля или снять срок (FR-005, FR-007)."""
    with db.begin():
        item = _require_task(db, key)
        require_course(db, data.course_id)
        for field, value in _values(data).items():
            setattr(item, field, value)
    return item


def delete_task(db: Session, key: UUID) -> None:
    """Удалить одну существующую задачу (FR-011)."""
    with db.begin():
        queries.remove(db, _require_task(db, key))


def summary(db: Session, key: UUID | None) -> dict[str, int]:
    """Определить границы текущего дня UTC (FR-006)."""
    with db.begin():
        require_course(db, key)
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        return queries.counts(db, key, now, start, start + timedelta(days=1))

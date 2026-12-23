"""Правила студенческого трекера."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models import Course, Task
from backend.repository import queries
from backend.schemas import CourseCreate, TaskCreate


class Problem(Exception):
    """Ошибка приложения, которую можно показать студенту."""

    def __init__(self, status: int, code: str, detail: str):
        self.status, self.code, self.detail = status, code, detail
        super().__init__(detail)


def require_course(db: Session, key: UUID | None) -> None:
    """Отличить неизвестный курс от пустого (FR-001, FR-004, FR-006)."""
    if key is not None and queries.course(db, key) is None:
        raise Problem(404, "course_not_found", "Курс не найден")


def add_course(db: Session, data: CourseCreate) -> Course:
    """Создать курс с уникальным именем (FR-003)."""
    item = Course(name=data.name)
    queries.insert(db, item)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if "UNIQUE constraint failed: courses.name" not in str(error.orig):
            raise
        raise Problem(409, "course_exists", "Такой курс уже есть") from error
    return item


def courses(db: Session, limit: int, offset: int) -> tuple[list[Course], int]:
    """Получить страницу курсов (FR-003)."""
    return queries.courses(db, limit, offset)


def add_task(db: Session, data: TaskCreate) -> Task:
    """Проверить курс и привести срок к UTC (FR-004)."""
    require_course(db, data.course_id)
    try:
        due = data.due_at.astimezone(timezone.utc).replace(tzinfo=None) if data.due_at else None
    except OverflowError as error:
        raise Problem(422, "validation_failed", "Срок вне диапазона") from error
    item = Task(course_id=data.course_id, title=data.title, due_at=due)
    queries.insert(db, item)
    db.commit()
    return item


def tasks(
    db: Session, key: UUID | None, done: str | None, limit: int, offset: int
) -> tuple[list[Task], int]:
    """Получить задания существующего курса либо всех курсов (FR-001)."""
    require_course(db, key)
    flag = None if done is None else done == "true"
    return queries.tasks(db, key, flag, limit, offset)


def set_done(db: Session, key: UUID, done: bool) -> Task:
    """Установить статус без инверсии при повторе запроса (FR-005)."""
    item = queries.task(db, key)
    if item is None:
        raise Problem(404, "task_not_found", "Задача не найдена")
    item.done = done
    db.commit()
    return item


def summary(db: Session, key: UUID | None) -> dict[str, int]:
    """Определить границы текущего дня UTC (FR-006)."""
    require_course(db, key)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return queries.counts(db, key, now, start, start + timedelta(days=1))

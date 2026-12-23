"""Параметризованные запросы Studyflow."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import Course, Task
from backend.schemas import TaskFilter


def course(db: Session, key: UUID) -> Course | None:
    """Найти курс по ключу (FR-001)."""
    return db.get(Course, key)


def task(db: Session, key: UUID) -> Task | None:
    """Найти задачу для FR-005."""
    return db.get(Task, key)


def courses(db: Session, limit: int, offset: int) -> tuple[list[Course], int]:
    """Прочитать страницу справочника (FR-003)."""
    total = db.scalar(select(func.count()).select_from(Course)) or 0
    query = select(Course).order_by(Course.name).limit(limit).offset(min(offset, total))
    return list(db.scalars(query)), total


def tasks(
    db: Session, filters: TaskFilter, done: bool | None, now: datetime
) -> tuple[list[Task], int]:
    """Применить фильтры до подсчёта и разбиения на страницы (FR-001, FR-008)."""
    query = select(Task)
    if filters.course_id is not None:
        query = query.where(Task.course_id == filters.course_id)
    if done is not None:
        query = query.where(Task.done == done)
    if filters.status == "overdue":
        query = query.where(Task.due_at < now)
    if filters.status == "upcoming":
        query = query.where(Task.due_at >= now)
    if filters.q:
        query = query.where(func.instr(func.fold(Task.title), filters.q.casefold()) > 0)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    ordered = query.order_by(Task.due_at.asc().nulls_last(), Task.id)
    page = ordered.limit(filters.limit).offset(min(filters.offset, total))
    return list(db.scalars(page)), total


def remove(db: Session, item: Task) -> None:
    """Пометить найденную задачу для удаления (FR-011)."""
    db.delete(item)


def counts(
    db: Session, key: UUID | None, now: datetime, start: datetime, end: datetime
) -> dict[str, int]:
    """Подсчитать четыре показателя за одно чтение (FR-006)."""
    active = Task.done.is_(False)
    query = select(
        func.count(Task.id).label("total"),
        func.count().filter(Task.done).label("completed"),
        func.count().filter(active, Task.due_at < now).label("overdue"),
        func.count().filter(active, Task.due_at >= start, Task.due_at < end).label("today"),
    )
    if key is not None:
        query = query.where(Task.course_id == key)
    return dict(db.execute(query).mappings().one())


def insert(db: Session, item: Course | Task) -> None:
    """Добавить объект в текущую транзакцию (FR-003, FR-004)."""
    db.add(item)

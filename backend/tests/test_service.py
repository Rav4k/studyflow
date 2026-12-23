"""Сервисные сценарии ЛР7 с временной SQLite без моков репозитория."""

from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest
from pydantic import ValidationError
from sqlalchemy.orm import Session

from backend.models import Base
from backend.repository.database import make_engine
from backend.schemas import CourseCreate, TaskCreate, TaskFilter, TaskUpdate
from backend.services import planner


@pytest.fixture
def db(tmp_path: Path) -> Iterator[Session]:
    """Создать новую файловую базу для каждого теста."""
    engine = make_engine(f"sqlite:///{tmp_path / 'studyflow.db'}")
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as session:
        yield session
    engine.dispose()


def test_create_edit_delete(db: Session) -> None:
    """Пройти путь от минимального ввода до повторного удаления (FR-004, 005, 007, 010, 011)."""
    key = planner.add_course(db, CourseCreate(name="Физика")).id
    task = planner.add_task(db, TaskCreate(course_id=key, title=" А "))
    assert task.title == "А" and not task.done and task.due_at is None
    edited = planner.update_task(
        db, task.id, TaskUpdate(title="Б" * 200, done=True, due_at="2027-01-01T04:30:00+03:00")
    )
    assert edited.due_at.isoformat() == "2027-01-01T01:30:00"
    planner.update_task(db, task.id, TaskUpdate(due_at=None))
    db.expunge_all()
    saved = planner.get_task(db, task.id)
    assert saved.due_at is None and saved.title == "Б" * 200 and saved.done
    planner.delete_task(db, task.id)
    for operation in (planner.get_task, planner.delete_task):
        with pytest.raises(planner.Problem) as failure:
            operation(db, task.id)
        assert failure.value.status == 404 and failure.value.code == "task_not_found"


@pytest.mark.parametrize("title", ["", " " * 5, "я" * 201])
def test_bad_input(db: Session, title: str) -> None:
    """Не сохранять невалидное название (FR-004)."""
    with pytest.raises(ValidationError):
        planner.add_task(db, TaskCreate(course_id=uuid4(), title=title))
    assert planner.tasks(db, TaskFilter()) == ([], 0)


@pytest.mark.parametrize("limit,offset", [(0, 0), (101, 0), (20, -1)])
def test_bad_page(limit: int, offset: int) -> None:
    """Отклонить неверные границы страницы (FR-001)."""
    with pytest.raises(ValidationError):
        TaskFilter(limit=limit, offset=offset)


def test_filters_and_order(db: Session) -> None:
    """Проверить срок, поиск, общий счётчик и фильтры (FR-001, FR-006, FR-008)."""
    a, b = [planner.add_course(db, CourseCreate(name=n)).id for n in ("А", "Б")]
    for course, title, due in [
        (a, "Отчёт 100%", None),
        (a, "Зачёт", "2099-12-01T16:00:00Z"),
        (a, "Экзамен", "2001-01-01T00:00:00Z"),
        (b, "Ответ", "2099-11-30T12:00:00Z"),
    ]:
        task = planner.add_task(db, TaskCreate(course_id=course, title=title, due_at=due))
    planner.update_task(db, task.id, TaskUpdate(done=True))
    items, total = planner.tasks(db, TaskFilter(course_id=a, status="open"))
    assert total == 3 and [t.title for t in items] == ["Экзамен", "Зачёт", "Отчёт 100%"]
    assert planner.tasks(db, TaskFilter(status="overdue")) == ([items[0]], 1)
    assert planner.tasks(db, TaskFilter(status="upcoming")) == ([items[1]], 1)
    assert planner.tasks(db, TaskFilter(status="done")) == ([task], 1)
    assert planner.tasks(db, TaskFilter(q="ОТЧЁТ 100%")) == ([items[2]], 1)
    assert planner.tasks(db, TaskFilter(q="%")) == ([items[2]], 1)
    assert planner.tasks(db, TaskFilter(course_id=a, limit=1, offset=1)) == ([items[1]], 3)
    assert planner.tasks(db, TaskFilter(limit=100, offset=40)) == ([], 4)
    assert planner.summary(db, a) == dict(total=3, today=0, overdue=1, completed=0)


def test_rejected_changes_rollback(db: Session) -> None:
    """Восстановить сессию после конфликта и не терять данные (FR-003, FR-007)."""
    key = planner.add_course(db, CourseCreate(name="ИТ")).id
    with pytest.raises(planner.Problem) as duplicate:
        planner.add_course(db, CourseCreate(name="ИТ"))
    assert duplicate.value.status == 409
    # После rollback ORM перечитывает атрибуты объекта в новой транзакции.
    task_id = planner.add_task(db, TaskCreate(course_id=key, title="А")).id
    with pytest.raises(planner.Problem) as invalid:
        planner.update_task(db, task_id, TaskUpdate(title="Б", course_id=uuid4()))
    assert invalid.value.code == "course_not_found"
    assert planner.get_task(db, task_id).title == "А"
    with pytest.raises(planner.Problem) as mismatch:
        planner.tasks(db, TaskFilter(status="open", done="true"))
    assert mismatch.value.status == 422

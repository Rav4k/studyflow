"""Границы контракта ввода ЛР7."""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from backend.schemas import TaskCreate, TaskUpdate


@pytest.mark.parametrize("size", [1, 120, 121, 200])
def test_title(size: int) -> None:
    """Принять название до 200 символов без срока (FR-004)."""
    task = TaskCreate(title=" я" + "я" * (size - 1) + " ", course_id=uuid4())
    assert len(task.title) == size and task.due_at is None


@pytest.mark.parametrize("title", ["", "  ", "я" * 201])
def test_invalid_title(title: str) -> None:
    """Отклонить пустое и слишком длинное название (FR-004, FR-007)."""
    with pytest.raises(ValidationError):
        TaskCreate(title=title, course_id=uuid4())
    with pytest.raises(ValidationError):
        TaskUpdate(title=title)


@pytest.mark.parametrize("body", [{}, {"title": None}, {"done": None}, {"course_id": None}])
def test_invalid_patch(body: dict) -> None:
    """Не допустить очистку обязательных полей (FR-005, FR-007)."""
    with pytest.raises(ValidationError):
        TaskUpdate(**body)

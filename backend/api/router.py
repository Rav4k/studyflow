"""HTTP-интерфейс по docs/openapi.json."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from backend.repository.database import session
from backend.schemas import (
    CourseCreate,
    CourseOut,
    Summary,
    TaskCreate,
    TaskFilter,
    TaskOut,
    TaskUpdate,
)
from backend.services import planner

router = APIRouter(prefix="/api")
Db = Annotated[Session, Depends(session)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]


@router.get("/health")
def health() -> dict[str, str]:
    """Проверить работоспособность процесса (FR-002)."""
    return {"status": "ok"}


@router.get("/courses")
def courses(db: Db, response: Response, limit: Limit = 20, offset: Offset = 0) -> list[CourseOut]:
    """Получить курсы (FR-003)."""
    items, total = planner.courses(db, limit, offset)
    response.headers["X-Total-Count"] = str(total)
    return [CourseOut.model_validate(item) for item in items]


@router.post("/courses", status_code=201)
def create_course(db: Db, data: CourseCreate) -> CourseOut:
    """Добавить уникальный курс (FR-003)."""
    return CourseOut.model_validate(planner.add_course(db, data))


@router.get("/tasks")
def tasks(
    db: Db,
    response: Response,
    filters: Annotated[TaskFilter, Query()],
) -> list[TaskOut]:
    """Получить отфильтрованную страницу задач (FR-001, FR-008)."""
    items, total = planner.tasks(db, filters)
    response.headers["X-Total-Count"] = str(total)
    return [TaskOut.model_validate(item) for item in items]


@router.post("/tasks", status_code=201)
def create_task(db: Db, data: TaskCreate) -> TaskOut:
    """Сохранить задачу (FR-004)."""
    return TaskOut.model_validate(planner.add_task(db, data))


@router.patch("/tasks/{task_id}")
def update_task(db: Db, task_id: UUID, data: TaskUpdate) -> TaskOut:
    """Изменить поля и статус задачи (FR-005, FR-007)."""
    return TaskOut.model_validate(planner.update_task(db, task_id, data))


@router.get("/tasks/{task_id}")
def get_task(db: Db, task_id: UUID) -> TaskOut:
    """Открыть задачу для редактирования (FR-010)."""
    return TaskOut.model_validate(planner.get_task(db, task_id))


@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(db: Db, task_id: UUID) -> None:
    """Удалить задачу после подтверждения в интерфейсе (FR-011)."""
    planner.delete_task(db, task_id)


@router.get("/summary")
def summary(db: Db, course_id: UUID | None = None) -> Summary:
    """Получить сводку без пагинации и фильтра статуса (FR-006)."""
    return Summary.model_validate(planner.summary(db, course_id))

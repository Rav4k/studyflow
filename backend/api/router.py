"""HTTP-интерфейс по docs/openapi.json."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from backend.repository.database import session
from backend.schemas import CourseCreate, CourseOut, Summary, TaskCreate, TaskOut, TaskUpdate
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
    course_id: UUID | None = None,
    done: Literal["true", "false"] | None = None,
    limit: Limit = 20,
    offset: Offset = 0,
) -> list[TaskOut]:
    """Получить отфильтрованную страницу задач (FR-001)."""
    items, total = planner.tasks(db, course_id, done, limit, offset)
    response.headers["X-Total-Count"] = str(total)
    return [TaskOut.model_validate(item) for item in items]


@router.post("/tasks", status_code=201)
def create_task(db: Db, data: TaskCreate) -> TaskOut:
    """Сохранить задачу (FR-004)."""
    return TaskOut.model_validate(planner.add_task(db, data))


@router.patch("/tasks/{task_id}")
def update_task(db: Db, task_id: UUID, data: TaskUpdate) -> TaskOut:
    """Изменить отметку выполнения (FR-005)."""
    # FR-007: перенос срока отложен, изменение due_at здесь запрещено.
    return TaskOut.model_validate(planner.set_done(db, task_id, data.done))


@router.get("/summary")
def summary(db: Db, course_id: UUID | None = None) -> Summary:
    """Получить сводку без пагинации и фильтра статуса (FR-006)."""
    return Summary.model_validate(planner.summary(db, course_id))

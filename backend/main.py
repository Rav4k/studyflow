"""Точка входа локального API Studyflow."""

import json
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from backend.api.health import router as health_router
from backend.api.router import router
from backend.config import settings
from backend.observability import log_response
from backend.repository.database import initialize
from backend.services.planner import Problem


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Создать схему при запуске локального приложения."""
    initialize()
    yield


contract = Path(__file__).resolve().parents[1] / "docs" / "openapi.json"
spec = json.loads(contract.read_text(encoding="utf-8"))
app = FastAPI(**spec["info"], lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[url.strip() for url in settings.cors_origins.split(",") if url.strip()],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "X-Request-ID"],
    expose_headers=["X-Total-Count", "X-Request-ID"],
)
app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(router, prefix=settings.api_prefix)
app.openapi_schema = spec
app.openapi_schema["paths"] = {
    settings.api_prefix + path.removeprefix("/api"): operation
    for path, operation in app.openapi_schema["paths"].items()
}


@app.exception_handler(Problem)
@app.exception_handler(HTTPException)
@app.exception_handler(RequestValidationError)
async def error_response(_: Request, error: Exception) -> JSONResponse:
    """Вернуть безопасную ошибку одного формата (FR-001–006)."""
    if isinstance(error, Problem):
        problem = error
    elif isinstance(error, RequestValidationError):
        if any(e["type"] == "json_invalid" for e in error.errors()):
            problem = Problem(400, "invalid_json", "Некорректный JSON")
        else:
            field = error.errors()[0]["loc"][-1]
            messages = {
                "title": "title: введи от 1 до 200 символов",
                "name": "name: введи от 1 до 60 символов",
                "course_id": "course_id: выбери существующий курс",
                "due_at": "due_at: проверь дату, время и часовой пояс",
            }
            problem = Problem(
                422, "validation_failed", messages.get(field, "Проверь данные запроса")
            )
    elif isinstance(error, HTTPException):
        problem = Problem(error.status_code, "http_error", "Путь или метод недоступен")
    else:
        problem = Problem(500, "internal_error", "Внутренняя ошибка")
    return JSONResponse(
        {"detail": problem.detail, "code": problem.code},
        status_code=problem.status,
        headers=error.headers if isinstance(error, HTTPException) else None,
    )


@app.middleware("http")
async def observe(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Записать длительность и идентификатор даже при сбое обработчика (FR-002)."""
    started = perf_counter()
    try:
        response = await call_next(request)
    except Exception as error:
        request.state.failure = error
        response = await error_response(request, error)
    log_response(request, response, started)
    return response

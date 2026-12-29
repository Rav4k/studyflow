"""Точка входа локального API Studyflow."""

import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from backend.api.router import router
from backend.config import settings
from backend.repository.database import initialize
from backend.services.planner import Problem


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Создать схему при запуске локального приложения."""
    initialize()
    yield


app = FastAPI(title="Studyflow", version="0.3.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[url.strip() for url in settings.cors_origins.split(",") if url.strip()],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "X-Request-ID"],
    expose_headers=["X-Total-Count", "X-Request-ID"],
)
app.include_router(router, prefix=settings.api_prefix)
contract = Path(__file__).resolve().parents[1] / "docs" / "openapi.json"
app.openapi_schema = json.loads(contract.read_text(encoding="utf-8"))
app.openapi_schema["paths"] = {
    settings.api_prefix + path.removeprefix("/api"): operation
    for path, operation in app.openapi_schema["paths"].items()
}


@app.exception_handler(Problem)
@app.exception_handler(HTTPException)
@app.exception_handler(RequestValidationError)
@app.exception_handler(Exception)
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
        {"detail": problem.detail, "code": problem.code}, status_code=problem.status
    )

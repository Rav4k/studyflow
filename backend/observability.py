"""Диагностика HTTP без пользовательских данных (FR-002)."""

import json
import logging
import re
import traceback
from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response

from backend.config import settings


class LogFormat(logging.Formatter):
    """Формировать одну запись на запрос или системное событие."""

    def format(self, record: logging.LogRecord) -> str:
        """Сохранить кадры стека без аргументов и текста исключения."""
        entry = {
            "timestamp": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "event": record.getMessage(),
            **getattr(record, "fields", {}),
        }
        if record.exc_info:
            kind, _, stack = record.exc_info
            entry["traceback"] = "".join(traceback.format_tb(stack)) + kind.__name__
        if settings.app_env == "production":
            return json.dumps(entry, ensure_ascii=False)
        return " ".join(f"{key}={value}" for key, value in entry.items())


handler = logging.StreamHandler()
handler.setFormatter(LogFormat())
logger = logging.getLogger("studyflow")
for name in ("studyflow", "uvicorn"):
    channel = logging.getLogger(name)
    channel.handlers = [handler]
    channel.setLevel(settings.log_level)
    channel.propagate = False
# Стандартный access-лог включает строку поиска вместе с URL.
logging.getLogger("uvicorn.access").disabled = True


def log_response(request: Request, response: Response, start: float) -> None:
    """Связать ответ и лог, исключить значения пути, строки поиска и тела."""
    request_id = request.headers.get("X-Request-ID", "")
    if not re.fullmatch(r"[a-zA-Z0-9._-]{1,64}", request_id):
        request_id = str(uuid4())
    response.headers["X-Request-ID"] = request_id
    path = getattr(request.scope.get("route"), "path", "")
    if path and settings.api_prefix + path in request.app.openapi_schema["paths"]:
        path = settings.api_prefix + path
    elif not path and request.url.path in ("/openapi.json", "/docs", "/redoc"):
        path = request.url.path
    fields = {
        "request_id": request_id,
        "method": request.method,
        "path": path or "<unmatched>",
        "status": response.status_code,
        "duration_ms": round((perf_counter() - start) * 1000, 3),
    }
    error = getattr(request.state, "failure", None)
    if error is not None:
        fields["traceback"] = (
            "".join(traceback.format_tb(error.__traceback__)) + type(error).__name__
        )
    logger.log(
        logging.ERROR if response.status_code >= 500 else logging.INFO,
        "request",
        extra={"fields": fields},
    )

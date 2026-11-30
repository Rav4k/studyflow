"""Маршруты API studyflow."""

from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health", summary="Проверка живости сервиса")
def health() -> dict[str, str]:
    """Вернуть признак работоспособности приложения (FR-002)."""
    return {"status": "ok"}

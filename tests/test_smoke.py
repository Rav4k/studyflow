"""Smoke-тесты каркаса studyflow."""

from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    """Health-check отвечает 200 и статусом ok."""
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unknown_route_returns_404() -> None:
    """Неизвестный маршрут возвращает 404."""
    response = client.get("/api/unknown")

    assert response.status_code == 404

"""Проверить живой сервер с тестовыми данными, удалить только созданную задачу."""

import json
import sys
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

base = sys.argv[1].rstrip("/")
http = build_opener(ProxyHandler({}))


def call(method: str, path: str, expected: int, body: dict | None = None) -> dict | list | None:
    """Сверить код, идентификатор и формат сообщения HTTP (FR-002)."""
    request = Request(
        base + path,
        data=json.dumps(body).encode() if body is not None else None,
        method=method,
        headers={"Content-Type": "application/json", "X-Request-ID": "smoke-" + uuid4().hex},
    )
    try:
        response = http.open(request, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        print(method, path.split("?")[0], response.status)
        if response.status != expected:
            raise SystemExit(f"FAIL: expected HTTP {expected}")
        if response.headers.get("X-Request-ID") != request.get_header("X-request-id"):
            raise SystemExit("FAIL: X-Request-ID")
        result = json.load(response) if expected != 204 else None
        if expected >= 400 and set(result) != {"detail", "code"}:
            raise SystemExit("FAIL: error schema")
        return result


def test_course() -> str:
    """Переиспользовать технический курс, если он уже создан (FR-003)."""
    name = "Studyflow smoke LR8"
    offset = 0
    while page := call("GET", f"/api/courses?limit=100&offset={offset}", 200):
        for course in page:
            if course["name"] == name:
                return course["id"]
        offset += len(page)
    return call("POST", "/api/courses", 201, {"name": name})["id"]


def smoke() -> None:
    """Пройти FR-002, FR-003, FR-004, FR-001, FR-010 и FR-011."""
    live = call("GET", "/api/health", 200)
    if live["status"] != "ok" or live["uptime_seconds"] < 0 or not live["timestamp"]:
        raise SystemExit("FAIL: liveness")
    if call("GET", "/api/health/ready", 200)["status"] != "ready":
        raise SystemExit("FAIL: readiness")
    spec = call("GET", "/openapi.json", 200)
    if spec["info"]["version"] != live["version"] or "/api/health/ready" not in spec["paths"]:
        raise SystemExit("FAIL: contract")
    course = test_course()
    title = "Smoke-" + uuid4().hex
    task = call("POST", "/api/tasks", 201, {"title": title, "course_id": course})
    path = "/api/tasks/" + task["id"]
    try:
        if task not in call("GET", "/api/tasks?q=" + title, 200):
            raise SystemExit("FAIL: list")
        call("POST", "/api/tasks", 422, {"title": "", "course_id": course})
    finally:
        call("DELETE", path, 204)
    call("GET", path, 404)
    call("GET", "/api/unknown", 404)
    call("PUT", "/api/tasks", 405)
    print("=== SMOKE PASSED ===")


if __name__ == "__main__":
    smoke()

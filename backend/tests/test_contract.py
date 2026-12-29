"""Проверки контракта Studyflow по примерам OpenAPI."""

import io
import json
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.observability import handler, settings
from backend.repository import database, queries

SPEC = json.loads((Path(__file__).parents[2] / "docs/openapi.json").read_text(encoding="utf-8"))
PATHS = SPEC["paths"]
TASK = PATHS["/api/tasks"]["post"]["requestBody"]["content"]["application/json"]["example"]


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """Изолировать каждый сценарий от студенческой базы."""
    engine = database.make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setattr(database, "engine", engine)
    with TestClient(app, raise_server_exceptions=False) as http:
        yield http
    engine.dispose()


def check_schema(data: object, schema: dict) -> None:
    """Сверить типы, обязательные поля, константы и форматы из контракта."""
    if "$ref" in schema:
        schema = SPEC["components"]["schemas"][schema["$ref"].split("/")[-1]]
    types = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}
    kind = schema["type"]
    if isinstance(kind, list):
        if data is None:
            assert "null" in kind
            return
        kind = next(t for t in kind if t != "null")
    assert type(data) is types[kind]
    if isinstance(data, dict):
        assert set(schema["required"]) <= data.keys() <= schema["properties"].keys()
        for key, value in data.items():
            check_schema(value, schema["properties"][key])
    elif isinstance(data, list):
        for item in data:
            check_schema(item, schema["items"])
    if "const" in schema:
        assert data == schema["const"]
    if schema.get("format") == "uuid":
        assert UUID(data).version == 4
    if schema.get("format") == "date-time":
        assert data.endswith("Z")
        stamp = datetime.fromisoformat(data.replace("Z", "+00:00"))
        if schema.get("title") != "Timestamp":
            assert stamp.second == 0


def check_response(response: httpx.Response, operation: dict, status: int) -> None:
    """Сравнить ответ httpx с описанием операции."""
    assert response.status_code == status, response.text
    contract = operation["responses"][str(status)]
    check_schema(response.json(), contract["content"]["application/json"]["schema"])
    for name in contract.get("headers", {}):
        assert int(response.headers[name]) >= len(response.json())


def test_examples(client: TestClient) -> None:
    """Пройти все операции на примерах, связав UUID из POST (FR-001–011)."""
    ids = {}
    visited = set()
    for path in PATHS:
        for method in ["post", "get", "patch"]:
            if method not in PATHS[path]:
                continue
            op = PATHS[path][method]
            params = {
                p["name"]: ids.get(p["name"], p["example"])
                for p in op["parameters"]
                if p["in"] == "query"
            }
            body = None
            if "requestBody" in op:
                body = op["requestBody"]["content"]["application/json"]["example"].copy()
                if "course_id" in body:
                    body["course_id"] = ids["course_id"]
            response = client.request(method, path.format(**ids), params=params, json=body)
            check_response(response, op, 201 if method == "post" else 200)
            result = response.json()
            if method == "post":
                ids["course_id" if path.endswith("courses") else "task_id"] = result["id"]
                assert result.items() >= body.items()
            if method == "get" and path in ("/api/tasks", "/api/courses"):
                assert len(result) == 1
            if method == "patch":
                assert result["done"] is True
            if path == "/api/summary":
                assert result == {"total": 1, "completed": 1, "overdue": 0, "today": 0}
            visited.add((path, method))
    path = "/api/tasks/{task_id}"
    check_delete(client, ids, path)
    visited.add((path, "delete"))
    assert visited == {(path, m) for path, ops in PATHS.items() for m in ops}


def check_delete(client: TestClient, ids: dict, path: str) -> None:
    """Проверить пустой ответ и оба случая обращения после удаления (FR-011)."""
    url = path.format(**ids)
    deleted = client.delete(url)
    assert deleted.status_code == 204 and deleted.content == b""
    assert "204" in PATHS[path]["delete"]["responses"]
    for method in ["delete", "get"]:
        missing = client.request(method, url)
        check_response(missing, PATHS[path][method], 404)
        assert missing.json()["code"] == "task_not_found"


@pytest.mark.parametrize(
    ("path", "method", "body", "status", "code"),
    [
        ("/api/tasks?course_id={id}", "get", None, 404, "course_not_found"),
        ("/api/tasks", "post", TASK, 404, "course_not_found"),
        ("/api/summary?course_id={id}", "get", None, 404, "course_not_found"),
        ("/api/tasks/{task_id}", "patch", {"done": True}, 404, "task_not_found"),
        ("/api/tasks/{task_id}", "patch", {"done": 1}, 422, "validation_failed"),
        ("/api/tasks?done=yes", "get", None, 422, "validation_failed"),
        ("/api/tasks?limit=101", "get", None, 422, "validation_failed"),
        ("/api/tasks?offset=-1", "get", None, 422, "validation_failed"),
        ("/api/tasks?course_id=x", "get", None, 422, "validation_failed"),
        ("/api/courses?limit=0", "get", None, 422, "validation_failed"),
        ("/api/courses", "post", {"name": "\x00Курс"}, 422, "validation_failed"),
        ("/api/tasks", "post", {**TASK, "title": "\x00А"}, 422, "validation_failed"),
        ("/api/courses", "post", {"name": " "}, 422, "validation_failed"),
        ("/api/courses", "post", {"name": "я" * 61}, 422, "validation_failed"),
        ("/api/summary?course_id=x", "get", None, 422, "validation_failed"),
        ("/api/tasks", "post", {**TASK, "due_at": "2027-01-01"}, 422, "validation_failed"),
        ("/api/tasks", "post", {**TASK, "title": "а" * 201}, 422, "validation_failed"),
        ("/api/tasks", "post", {**TASK, "title": " "}, 422, "validation_failed"),
        ("/api/tasks", "post", {**TASK, "done": True}, 422, "validation_failed"),
    ],
)
def test_errors(
    client: TestClient, path: str, method: str, body: dict | None, status: int, code: str
) -> None:
    """Проверить отказ без изменения данных (FR-001, FR-003–006)."""
    response = client.request(method, path.format(id=uuid4(), task_id=uuid4()), json=body)
    check_response(response, PATHS[path.split("?")[0]][method], status)
    assert response.json()["code"] == code
    assert client.get("/api/tasks").json() == []


def test_courses(client: TestClient) -> None:
    """Проверить пробелы, регистр, дубликат и пустой курс (FR-003)."""
    name = "А" * 60
    course = client.post("/api/courses", json={"name": f" {name} "}).json()
    assert course["name"] == name
    duplicate = client.post("/api/courses", json={"name": name})
    check_response(duplicate, PATHS["/api/courses"]["post"], 409)
    assert duplicate.json()["code"] == "course_exists"
    assert client.post("/api/courses", json={"name": name.lower()}).status_code == 201
    page = client.get("/api/courses?limit=1")
    assert page.headers["X-Total-Count"] == "2" and page.json() == [course]
    assert client.get("/api/tasks", params={"course_id": course["id"]}).json() == []
    broken = client.post("/api/courses", content="{", headers={"Content-Type": "application/json"})
    check_response(broken, PATHS["/api/courses"]["post"], 400)
    assert broken.json()["code"] == "invalid_json"


def test_paging(client: TestClient) -> None:
    """Проверить фильтры, порядок UUID и обе страницы FR-001."""
    key = client.post("/api/courses", json={"name": "А"}).json()["id"]
    other = client.post("/api/courses", json={"name": "Б"}).json()["id"]
    client.post("/api/tasks", json={**TASK, "course_id": other})
    items = [client.post("/api/tasks", json={**TASK, "course_id": key}).json() for _ in range(26)]
    client.patch("/api/tasks/" + items.pop()["id"], json={"done": True})
    params = {"course_id": key, "done": "false"}
    first = client.get("/api/tasks", params=params)
    second = client.get("/api/tasks", params={**params, "offset": 20})
    assert first.headers["X-Total-Count"] == second.headers["X-Total-Count"] == "25"
    assert len(first.json()) == 20 and len(second.json()) == 5
    assert first.json() + second.json() == sorted(items, key=lambda row: row["id"])
    assert client.get("/api/tasks?offset=27").json() == []
    assert client.get("/api/tasks").headers["X-Total-Count"] == "27"


def test_deadlines(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверить границы суток, повтор PATCH и повторное открытие (FR-004–006)."""

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 24, 12, tzinfo=tz)

    monkeypatch.setattr("backend.services.planner.datetime", Clock)
    key = client.post("/api/courses", json={"name": "А"}).json()["id"]
    for due in ["2026-12-25T00:00:00Z", "2026-12-24T12:00:00Z", "2026-12-24T03:00:00+03:00"]:
        item = client.post(
            "/api/tasks", json={"course_id": key, "title": "Я" * 120, "due_at": due}
        ).json()
    assert item["due_at"] == "2026-12-24T00:00:00Z"
    assert client.get("/api/tasks").json()[0] == item
    for done in [True, True, False]:
        response = client.patch("/api/tasks/" + item["id"], json={"done": done})
        assert response.json()["done"] is done
        assert client.get("/api/summary").json() == {
            "total": 3,
            "completed": int(done),
            "overdue": int(not done),
            "today": 2 - int(done),
        }
    database.engine.dispose()
    database.initialize()
    assert client.get("/api/tasks").json()[0] == item


def test_internal_failure(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """При сбое хранилища сохранить безопасную ошибку и живой FR-002."""

    def fail(*args: object) -> None:
        raise RuntimeError("private")

    monkeypatch.setattr(queries, "courses", fail)
    response = client.get("/api/courses")
    check_response(response, PATHS["/api/courses"]["get"], 500)
    assert "private" not in response.text
    check_response(client.get("/api/health"), PATHS["/api/health"]["get"], 200)


def test_missing_database(client: TestClient) -> None:
    """Потеря файла БД должна менять только готовность, без создания пустой БД (FR-002)."""
    path = Path(database.engine.url.database)
    assert client.get("/api/health/ready").status_code == 200
    database.engine.dispose()
    moved = path.rename(path.with_suffix(".offline"))
    try:
        assert client.get("/api/health").status_code == 200
        response = client.get("/api/health/ready")
        check_response(response, PATHS["/api/health/ready"]["get"], 503)
        assert not path.exists()
    finally:
        database.engine.dispose()
        moved.replace(path)
    assert client.get("/api/health/ready").status_code == 200


def test_request_logs(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Сверить JSON-журнал с реальными запросами, включая непредвиденный сбой."""
    stream = io.StringIO()
    monkeypatch.setattr(handler, "stream", stream)
    monkeypatch.setattr(settings, "app_env", "production")
    course = client.post("/api/courses", json={"name": "Проверка"}).json()
    title = "Иван Петров, ivan@example.com"
    result = client.post(
        "/api/tasks",
        headers={"X-Request-ID": "demo-8"},
        json={"title": title, "course_id": course["id"]},
    )
    assert result.status_code == 201 and result.headers["X-Request-ID"] == "demo-8"
    response = client.get("/api/tasks", params={"q": title})
    assert UUID(response.headers["X-Request-ID"]).version == 4

    def fail(*args: object) -> None:
        raise RuntimeError(title)

    monkeypatch.setattr(queries, "courses", fail)
    failure = client.get("/api/courses")
    assert failure.status_code == 500
    log = stream.getvalue()
    assert all(value not in log for value in ("Иван", "ivan", "example.com"))
    records = [json.loads(line) for line in log.splitlines()]
    assert records[1]["request_id"] == "demo-8"
    assert records[1]["method"] == "POST" and records[1]["status"] == 201
    assert records[2]["path"] == "/api/tasks" and records[2]["duration_ms"] >= 0
    assert records[3]["request_id"] == failure.headers["X-Request-ID"]
    assert "RuntimeError" in records[3]["traceback"] and "fail" in records[3]["traceback"]


@pytest.mark.parametrize(("method", "path", "status"), [("GET", "/x", 404), ("PUT", "/tasks", 405)])
def test_http_errors(client: TestClient, method: str, path: str, status: int) -> None:
    """Проверить формат ошибок и защиту от подмены идентификатора (FR-002)."""
    response = client.request(method, "/api" + path, headers={"X-Request-ID": "invalid id"})
    assert response.status_code == status
    assert set(response.json()) == {"detail", "code"}
    assert UUID(response.headers["X-Request-ID"]).version == 4

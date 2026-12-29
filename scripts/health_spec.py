"""Обновить FR-002 в контракте ЛР7 из схем проверок готовности и живости."""

import json
from copy import deepcopy
from pathlib import Path

from backend.api.health import Health, Ready

path = Path(__file__).resolve().parents[1] / "docs" / "openapi.json"
spec = json.loads(path.read_text(encoding="utf-8"))
spec["info"]["version"] = "0.4.0"
schemas = spec["components"]["schemas"]
schemas["Health"] = Health.model_json_schema()
schemas["Ready"] = Ready.model_json_schema()
live = spec["paths"]["/api/health"]["get"]
live["responses"]["200"]["content"]["application/json"]["example"] = {
    "status": "ok",
    "version": spec["info"]["version"],
    "uptime_seconds": 18,
    "timestamp": "2026-12-29T16:00:15Z",
}
ready = deepcopy(live)
ready.update(
    summary="Проверить готовность",
    description="FR-002. Чтение таблиц SQLite без создания нового файла.",
    operationId="get_readiness",
)
responses = ready["responses"]
responses["200"]["description"] = "База доступна"
responses["200"]["content"]["application/json"] = {
    "schema": {"$ref": "#/components/schemas/Ready"},
    "example": {"status": "ready"},
}
responses["503"] = deepcopy(responses["500"])
responses["503"]["description"] = "База данных недоступна"
responses["503"]["content"]["application/json"]["example"] = {
    "detail": "База данных недоступна",
    "code": "database_unavailable",
}
spec["paths"]["/api/health/ready"] = {"get": ready}
path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

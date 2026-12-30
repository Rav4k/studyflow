# Studyflow · ЛР5

- Исходный этап завершён в `a056654`. Ветка `lab/5` содержит каркас с исправленной точкой входа и настройками инструментов. [Запуск](README.md) и [отчёт](docs/report_LR5.md).
- `backend/main.py` подключает `backend/api/router.py`. Проверка FR-002 — `GET /api/health`. Запусти `python -m pytest -q` и `ruff check .` в окружении проекта. [FR-001](docs/PRD.md) реализован на следующем этапе.
- `frontend/index.html` загружает `src/main.tsx` и `src/App.tsx`. В frontend выполни `npm ci`, `npm run lint`, `npm run format:check` и `npm run build`.
- Настройки агента — `opencode.json`, `AGENTS.md`, `.opencode/`, `.continue/`. [Журнал](docs/prompts.md) и [ответы для защиты](docs/questions_LR5.md).

# Studyflow · Карта проекта

- Ветка master. ЛР5 — настройка OpenCode и правила AGENTS.md, docs/development-standards.md. ЛР6 — [отчёт](docs/report_LR6.md), [требования](docs/PRD.md), [матрица](docs/TRACE.md).
- Из корня репозитория в окружении Python 3.10+ запустить `python -m uvicorn backend.main:app --port 8000`. Установка описана в README.md. Конфигурация DATABASE_URL читается из окружения в backend/config.py.
- backend/main.py подключает docs/openapi.json и обработчики ошибок. Путь данных — backend/api/router.py → services/planner.py → repository/queries.py. Таблицы создаются при запуске через repository/database.py. Модели и схемы — backend/models и backend/schemas.
- В frontend запустить `npm ci`, затем `npm run dev`. Vite проксирует /api к API_TARGET. Страница — src/pages/TasksPage.tsx, клиент — src/api/client.ts, типы — src/api/types.ts. Макеты — docs/SCREENS.md.
- Из корня в активной .venv — `ruff check .`, `ruff format --check .`, `python -m pytest -q`. Контрактные тесты находятся в backend/tests/test_contract.py, базовые — в tests/test_smoke.py. Валидатор из задания запускается отдельно через `python -m openapi_spec_validator docs/openapi.json`. Из frontend — `npm run build`.
- Сроки внутри SQLite в UTC, формы используют местное время. Сводка учитывает курс и не зависит от пагинации и фильтра done. Перенос, поиск и напоминания исключены из этой версии.

- [ЛР5](docs/report_LR5.md) и [общий журнал](docs/prompts.md). В frontend команда `npm run lint` выполняет ESLint, `npm run format:check` проверяет Prettier, `npm run build` проверяет типы и собирает Vite.

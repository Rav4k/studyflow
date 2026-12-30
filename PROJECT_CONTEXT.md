# Studyflow · ЛР7

- Корень рабочей копии studyflow-lr7, ветка feature/implementation. База ЛР6 осталась в соседнем проекте master. [Подготовка и тесты](README.md), [отчёт ЛР7](docs/reviews/lr7-report.md).
- На Windows двойной щелчок по «Запустить ЛР7.bat». Для раздельного запуска из корня с активной .venv — `python -m uvicorn backend.main:app --port 8007 --no-access-log`. Из frontend установить API_TARGET=http://127.0.0.1:8007 и выполнить `npm run dev -- --host 127.0.0.1 --port 5177`. VITE_API_URL задаёт префикс маршрутов, по умолчанию /api.
- backend/main.py подключает docs/openapi.json и обработчики ошибок. Путь данных — backend/api/router.py → services/planner.py → repository/queries.py. Таблицы создаёт repository/database.py в отдельном файле studyflow-lr7.db. Схемы и ограничения — backend/schemas и backend/models.
- В frontend/src страница pages/TasksPage.tsx собирает компоненты, pages/usePlanner.ts управляет запросами и действиями. Стили — styles.css и styles/tokens.css. Из frontend команда npm run generate обновляет api/types.ts и api/client.ts. Обработка HTTP — api/http.ts.
- Из корня в активной .venv — ruff check ., ruff format --check ., python -m pytest -q. Тесты в backend/tests и tests. В frontend — npm run lint, npm test, npm run build, npm run contrast. Для независимой проверки спецификации вне .venv использован системный Python с openapi-spec-validator (см. [README](README.md)).
- [Требования](docs/PRD.md), [матрица](docs/TRACE.md), [экраны](docs/SCREENS.md). Локальный ввод времени, хранение UTC. Срок необязателен. Реализованы 10 Must. FR-009 исключает рассылки.

- [ЛР5](docs/report_LR5.md) и [общий журнал](docs/prompts.md). В frontend команда `npm run lint` выполняет ESLint, `npm run format:check` проверяет Prettier, `npm run build` проверяет типы и собирает Vite.

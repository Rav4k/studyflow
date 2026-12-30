# Studyflow · ЛР8

- Корень studyflow-lr8, ветка feature/deploy от feature/implementation. [Запуск](README.md), [отчёт ЛР8](docs/report_LR8.md), [ЛР7](docs/reviews/lr7-report.md).
- [Порядок сдачи и проверки ЛР5–8](docs/LABS.md).
- Публичный origin — [Rav4k/studyflow](https://github.com/Rav4k/studyflow). [GitHub Actions](https://github.com/Rav4k/studyflow/actions/workflows/ci.yml) проверяет исходники и два контейнера. [Печатная версия отчёта](docs/report_LR8.pdf).
- На Windows «Запустить ЛР8.bat» запускает API на 8008 и Vite на 5178. Отдельная база studyflow-lr8.db. В Compose API на 8000, Nginx на 8080, том /data. Ключ production обязателен. Пример настроек в .env.example.
- backend/main.py подключает docs/openapi.json, CORS и обработчики ошибок. backend/config.py читает окружение. Журналы в backend/observability.py. Живость и готовность в backend/api/health.py. Путь данных — backend/api/router.py → services/planner.py → repository/queries.py. Таблицы создаёт repository/database.py. Схемы и ограничения — backend/schemas и backend/models.
- В frontend/src страница pages/TasksPage.tsx собирает компоненты, pages/usePlanner.ts управляет запросами и действиями. Стили — styles.css и styles/tokens.css. Из frontend команда npm run generate обновляет api/types.ts и api/client.ts. Обработка HTTP — api/http.ts.
- Python 3.12 в CI и Docker, локально также 3.11, requirements-dev.txt, npm ci. Из корня запусти `bash scripts/check.sh`, против работающего сервера на тестовой БД — `bash scripts/smoke.sh http://127.0.0.1:8008`. Тесты в backend/tests, tests и frontend/tests. Схемы FR-002 обновляет `python -m scripts.health_spec`. [CI](docs/CI.md) и [сопровождение](docs/MAINTENANCE.md).
- [Требования](docs/PRD.md), [матрица](docs/TRACE.md), [экраны](docs/SCREENS.md). Локальный ввод времени, хранение UTC. Срок необязателен. Реализованы 10 Must. FR-009 исключает рассылки.

- [ЛР5](docs/report_LR5.md) и [общий журнал](docs/prompts.md). В frontend команда `npm run lint` выполняет ESLint, `npm run format:check` проверяет Prettier, `npm run build` проверяет типы и собирает Vite.

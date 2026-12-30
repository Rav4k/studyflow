# Studyflow · ЛР8. Развёртывание и сопровождение

[Отчёт в PDF](docs/report_LR8.pdf) · [Прогоны GitHub Actions](https://github.com/Rav4k/studyflow/actions/workflows/ci.yml) · [Проверка ЛР8 в облаке](https://github.com/Rav4k/studyflow/actions/runs/52623764767)

[Отчёт ЛР8](docs/report_LR8.md) · [Результаты измерений](docs/reviews/lr8-observed.json) · [Проверки CI](docs/CI.md) · [Сопровождение](docs/MAINTENANCE.md) · [Инцидент](docs/incidents/INC-001.md) · [Ответы для защиты](docs/questions_LR8.md)

[Общий отчёт ЛР5–8 в PDF](docs/Studyflow_LR5-8.pdf) · [Все четыре работы и порядок защиты](docs/LABS.md) · [Сквозной журнал промптов](docs/prompts.md) · [Общие требования курса](https://gitverse.ru/AShukhman/Open_Code_lab/content/master/Лабораторные_работы/Лабораторные_работы/README.md)

Ветка `feature/deploy` продолжает ЛР7 от коммита `51bd43f`. Код обслуживает одного студента на личном компьютере. Авторизации нет. Не открывай доступ к портам из внешней сети.

Сквозной проект курса «AI-ориентированная разработка на базе OpenCode».
ЛР5 создаёт минимально жизнеспособную основу: структуру каталогов,
правила для агента, конфигурацию OpenCode, команду, субагента и навык.

**ЛР7** · [Отчёт](docs/reviews/lr7-report.md) · [Проверка в браузере](docs/reviews/lr7-manual.md) · [Ревью сервера](docs/reviews/lr7-backend.md) · [Рефакторинг](docs/reviews/lr7-refactor.md) · [Контрольные вопросы](docs/questions_LR7.md)

В ЛР7 появились поиск, редактирование и удаление заданий, снятие срока и просмотр ближайших дедлайнов. Ветка ЛР7 — feature/implementation. ЛР6 сохранена в master.

В ЛР6 реализованы курсы, задачи, выборка по сроку и статусу, сводка и
сохранение в SQLite. [Отчёт](docs/report_LR6.md) · [Карта проекта](PROJECT_CONTEXT.md)

## Стек

- **Бэкенд** — Python 3.12 в Docker и CI, FastAPI, SQLAlchemy, Pydantic Settings, SQLite.
- **Фронтенд:** React 18, TypeScript (strict), Vite.
- **Тесты и качество:** pytest, httpx, Ruff, ESLint, Prettier.
- **Агентная среда:** OpenCode (CLI + расширение VS Code), Continue.

## Быстрый старт в Windows

Чтобы получить проект с историей, выполни в каталоге для новых проектов `git clone -b feature/deploy https://github.com/Rav4k/studyflow.git studyflow-lr8` и перейди в созданную папку. Если у тебя уже есть рабочая копия или распакованный архив, клонирование можно пропустить.

Открой **Запустить ЛР8.bat**. Локальный вариант работает без Docker. Скрипт ждёт готовности БД и открывает [список задач](http://127.0.0.1:5178/). [Документация API](http://127.0.0.1:8008/docs) работает на порту 8008. Для остановки закрой окна Studyflow LR8 с API и Web.

Для чистой установки понадобятся Python 3.12 или 3.11 и Node.js 22 или 24 с npm. В корне распакованного проекта один раз выполни команды PowerShell. Если на компьютере только Python 3.11, укажи `py -3.11` в первой команде.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
Set-Location frontend
npm.cmd ci
Set-Location ..
```

Для одного API достаточно `requirements.txt`. Команда запуска из корня проекта в активной .venv — `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8008 --no-access-log`. Во втором терминале открой frontend и выполни `npm run dev -- --host 127.0.0.1 --port 5178 --strictPort`. При первом запуске создаётся studyflow-lr8.db. Сначала добавь курс, затем создай задачу. Старые БД оставь в каталогах предыдущих работ.

## Запуск в Docker Compose

Открой Docker Desktop с Linux-контейнерами. В PowerShell из корня проекта запусти команды ниже. Ключ действует в этом окне, в файл он не записывается. Пустое значение в .env.example подходит только для разработки.

```powershell
$env:SECRET_KEY = [Guid]::NewGuid().ToString("N")
docker compose up -d --build --wait
docker compose ps
curl.exe -fsS http://127.0.0.1:8000/api/health/ready
```

Открой [интерфейс](http://127.0.0.1:8080/) или [API](http://127.0.0.1:8000/docs). Для остановки выполни `docker compose down` в том же окне. Данные сохраняются на отдельном томе. У команд Compose должен быть задан SECRET_KEY, включая команды просмотра состояния и остановки. Если порт занят, перед запуском задай другой API_PORT или WEB_PORT в том же окружении.

### Настройки

Переменные среды имеют приоритет над .env. APP_ENV принимает development или production. В production ключ обязателен, шаблон change-me отклоняется. Этот параметр служит проверкой конфигурации, пользовательских сессий в проекте нет. LOG_LEVEL управляет подробностью журнала. DATABASE_URL указывает на файл SQLite. CORS_ORIGINS содержит адреса через запятую.

Для ручного запуска с собственным префиксом укажи одинаковый путь в API_PREFIX и VITE_API_URL. Для отдельного домена VITE_API_URL должен заканчиваться префиксом API. API_TARGET задаёт адрес прокси Vite. После изменения настроек перезапусти оба процесса. Готовые BAT, Compose и smoke-сценарий рассчитаны на /api. В сборке Nginx и API работают с одного источника через /api.

## Проверки

```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest backend/tests/test_contract.py -v
.\.venv\Scripts\python.exe -m pytest backend/tests/test_service.py -q
Set-Location frontend
npm.cmd run generate
npm.cmd run contrast
npm.cmd run lint
npm.cmd run format:check
npx.cmd --no-install tsc --noEmit
npm.cmd test
npm.cmd run build
Set-Location ..
```

Полный прогон в Git Bash — `bash scripts/check.sh`. Для проверки запущенного API на тестовой БД выполни `bash scripts/smoke.sh http://127.0.0.1:8008`. Скрипт оставляет один служебный курс, задачу удаляет. [Инструкция для CI](docs/CI.md) описывает проверки и условия запуска. Схемы FR-002 обновляются командой `python -m scripts.health_spec`, затем запусти `npm run generate` в frontend.

## Структура

```text
backend/            FastAPI-приложение (api, models, schemas, services, repository)
frontend/           React + TypeScript (src/api, src/components, src/pages)
tests/              pytest
docs/               правила, PRD, журнал промптов, отчёт
.opencode/          команда /feature, субагент code-reviewer, навык api-design
.continue/          конфигурация Continue и общие правила
AGENTS.md           постоянные правила проекта для агента
opencode.json       конфигурация OpenCode
```

## Документация

- [AGENTS.md](AGENTS.md) — правила проекта для агента.
- [docs/development-standards.md](docs/development-standards.md) — детальные стандарты разработки.
- [docs/PRD.md](docs/PRD.md) — требования и [связь с проверками](docs/TRACE.md).
- [docs/prompts.md](docs/prompts.md) — журнал промптов.
- [docs/report_LR5.md](docs/report_LR5.md) — отчёт по ЛР5. [16 вопросов к защите](docs/questions_LR5.md).
- [docs/questions_LR6.md](docs/questions_LR6.md) — ответы на 16 контрольных вопросов.


## Инструменты ЛР5

В OpenCode проверь `opencode --version`, `opencode models` и `opencode debug config`. Для VS Code нужны расширения `sst-dev.opencode` и `Continue.continue`. Команда OpenCode в редакторе открывает терминал и запускает `opencode` из PATH.

[Профиль Continue](.continue/config.yaml) рассчитан на локальный Ollama. На подготовленном компьютере после остановки контейнера выполни `docker start studyflow-ollama`. Для проверки списка моделей используй `docker exec studyflow-ollama ollama list`. Остановить сервис можно командой `docker stop studyflow-ollama`.

На другом компьютере с Ollama загрузи `ollama pull qwen3:1.7b` и `ollama pull qwen2.5-coder:1.5b`. В локальной конфигурации Continue выбери модели из раздела models профиля. Существующие настройки сохрани. Для работы самого трекера модели и расширения не нужны.

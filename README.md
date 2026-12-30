# studyflow — учебный трекер дедлайнов

Сквозной проект курса «AI-ориентированная разработка на базе OpenCode».
ЛР5 создаёт минимально жизнеспособную основу: структуру каталогов,
правила для агента, конфигурацию OpenCode, команду, субагента и навык.

**ЛР7** · [Отчёт](docs/reviews/lr7-report.md) · [Проверка в браузере](docs/reviews/lr7-manual.md) · [Ревью сервера](docs/reviews/lr7-backend.md) · [Рефакторинг](docs/reviews/lr7-refactor.md) · [Контрольные вопросы](docs/questions_LR7.md)

В этой версии можно искать, редактировать и удалять задания, снимать срок и просматривать ближайшие дедлайны. Проект в ветке feature/implementation. ЛР6 сохранена в master.

В ЛР6 реализованы курсы, задачи, выборка по сроку и статусу, сводка и
сохранение в SQLite. [Отчёт](docs/report_LR6.md) · [Карта проекта](PROJECT_CONTEXT.md)

## Стек

- **Бэкенд:** Python 3.12 (локально также 3.11), FastAPI, SQLAlchemy, Pydantic, SQLite.
- **Фронтенд:** React 18, TypeScript (strict), Vite.
- **Тесты и качество:** pytest, httpx, Ruff, ESLint, Prettier.
- **Агентная среда:** OpenCode (CLI + расширение VS Code), Continue.

## Быстрый старт в Windows

На подготовленном компьютере открой файл **Запустить ЛР7.bat**. Он поднимает API на 8007 и интерфейс на 5177. Откроется http://127.0.0.1:5177/ . Окна Studyflow можно свернуть. Для остановки закрой оба окна ЛР7. Документация — http://127.0.0.1:8007/docs .

После распаковки архива на другом компьютере понадобятся Python 3.12 или 3.11 и Node.js 22 или 24 с npm. Проверено на Node.js 24. При установленном Python 3.11 используй `py -3.11` в первой команде. В папке `studyflow-lr7` один раз выполни команды PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm.cmd ci
Set-Location ..
```

База studyflow-lr7.db создаётся автоматически. Сначала добавь курс, затем создай задачу. Старую БД ЛР6 подключать нельзя из-за различий ограничений SQL. В архиве есть исходные файлы, отчёты и история Git. Локальные базы, виртуальное окружение и node_modules исключены.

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

Контрактные и сервисные тесты входят в общий набор. Для отдельной проверки самого файла спецификации использовался установленный в системе `openapi-spec-validator` 0.9.0. Команда из корня проекта — `python -m openapi_spec_validator docs/openapi.json`. Для запуска приложения и тестов этот инструмент не требуется.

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
- [docs/PRD.md](docs/PRD.md) — требования ЛР7 и [связь с проверками](docs/TRACE.md).
- [docs/prompts.md](docs/prompts.md) — журнал промптов.
- [docs/report_LR5.md](docs/report_LR5.md) — отчёт по ЛР5. [16 вопросов к защите](docs/questions_LR5.md).
- [docs/questions_LR6.md](docs/questions_LR6.md) — ответы на 16 контрольных вопросов.


## Инструменты ЛР5

В OpenCode проверь `opencode --version`, `opencode models` и `opencode debug config`. Для VS Code нужны расширения `sst-dev.opencode` и `Continue.continue`. Команда OpenCode в редакторе открывает терминал и запускает `opencode` из PATH.

[Профиль Continue](.continue/config.yaml) рассчитан на локальный Ollama. На подготовленном компьютере после остановки контейнера выполни `docker start studyflow-ollama`. Для проверки списка моделей используй `docker exec studyflow-ollama ollama list`. Остановить сервис можно командой `docker stop studyflow-ollama`.

На другом компьютере с Ollama загрузи `ollama pull qwen3:1.7b` и `ollama pull qwen2.5-coder:1.5b`. В локальной конфигурации Continue выбери модели из раздела models профиля. Существующие настройки сохрани. Для работы самого трекера модели и расширения не нужны.

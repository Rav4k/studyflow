# studyflow — учебный трекер дедлайнов

Сквозной проект курса «AI-ориентированная разработка на базе OpenCode».
ЛР5 создаёт минимально жизнеспособную основу: структуру каталогов,
правила для агента, конфигурацию OpenCode, команду, субагента и навык.

**ЛР7** · [Отчёт](docs/reviews/lr7-report.md) · [Ручная проверка](docs/reviews/lr7-manual.md) · [Контрольные вопросы](docs/questions_LR7.md)

В этой версии можно искать, редактировать и удалять задания, снимать срок и просматривать ближайшие дедлайны. Проект в ветке feature/implementation. ЛР6 сохранена в master.

В ЛР6 реализованы курсы, задачи, выборка по сроку и статусу, сводка и
сохранение в SQLite. [Отчёт](docs/report_LR6.md) · [Карта проекта](PROJECT_CONTEXT.md)

## Стек

- **Бэкенд:** Python 3.10+, FastAPI, SQLAlchemy, Pydantic, SQLite.
- **Фронтенд:** React 18, TypeScript (strict), Vite.
- **Тесты и качество:** pytest, httpx, ruff.
- **Агентная среда:** OpenCode (CLI + расширение VS Code), Continue.

## Быстрый старт в Windows

На подготовленном компьютере открой файл **Запустить ЛР7.bat**. Он поднимает API на 8007 и интерфейс на 5177. Откроется http://127.0.0.1:5177/ . Окна Studyflow можно свернуть. Для остановки закрой оба окна ЛР7. Документация — http://127.0.0.1:8007/docs .

После распаковки архива на другом компьютере установи Python 3.11 и Node.js с npm, затем из папки проекта выполни один раз в PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
cd frontend
npm.cmd ci
cd ..
```

База studyflow-lr7.db создаётся автоматически. Пустая база начинается с добавления курса. Старую БД ЛР6 подключать нельзя из-за различий ограничений SQL. Архив содержит только исходные файлы и историю, без локальных данных студента.

## Проверки

```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m pytest -q
cd frontend
npm.cmd run generate
npm.cmd run contrast
npm.cmd run lint
npm.cmd test
npm.cmd run build
```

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
- [docs/PRD.md](docs/PRD.md) — требования ЛР6.
- [docs/prompts.md](docs/prompts.md) — журнал промптов.
- [docs/report_LR5.md](docs/report_LR5.md) — отчёт по ЛР5.
- [docs/questions_LR6.md](docs/questions_LR6.md) — ответы на 16 контрольных вопросов.

# studyflow — учебный трекер дедлайнов

Сквозной проект курса «AI-ориентированная разработка на базе OpenCode».
ЛР5 создаёт минимально жизнеспособную основу: структуру каталогов,
правила для агента, конфигурацию OpenCode, команду, субагента и навык.

## Стек

- **Бэкенд:** Python 3.10+, FastAPI, SQLAlchemy, Pydantic, SQLite.
- **Фронтенд:** React 18, TypeScript (strict), Vite.
- **Тесты и качество:** pytest, httpx, ruff.
- **Агентная среда:** OpenCode (CLI + расширение VS Code), Continue.

## Быстрый старт

```bash
python -m venv .venv
# Windows
.venv\Scripts\pip install -r requirements.txt
# Linux/macOS
# .venv/bin/pip install -r requirements.txt

uvicorn backend.main:app --reload --port 8000
```

Проверка:

```bash
pytest -q
ruff check . && ruff format --check .
```

Фронтенд:

```bash
cd frontend
npm install
npm run dev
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
- [docs/PRD.md](docs/PRD.md) — черновик требований (расширяется в ЛР6).
- [docs/prompts.md](docs/prompts.md) — журнал промптов.
- [docs/report_LR5.md](docs/report_LR5.md) — отчёт по ЛР5.

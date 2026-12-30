# studyflow — учебный трекер дедлайнов

Сквозной проект курса «AI-ориентированная разработка на базе OpenCode».
ЛР5 создаёт минимально жизнеспособную основу: структуру каталогов,
правила для агента, конфигурацию OpenCode, команду, субагента и навык.

В ЛР6 реализованы курсы, задачи, выборка по сроку и статусу, сводка и
сохранение в SQLite. [Отчёт](docs/report_LR6.md) · [Карта проекта](PROJECT_CONTEXT.md)

## Стек

- **Бэкенд:** Python 3.12 (локально также 3.11), FastAPI, SQLAlchemy, Pydantic, SQLite.
- **Фронтенд:** React 18, TypeScript (strict), Vite.
- **Тесты и качество:** pytest, httpx, Ruff, ESLint, Prettier.
- **Агентная среда:** OpenCode (CLI + расширение VS Code), Continue.

## Быстрый старт

```bash
py -3.12 -m venv .venv
# Для Python 3.11 под Windows замени -3.12 на -3.11.
# Windows
.venv\Scripts\pip install -r requirements.txt
# Linux/macOS
# python3.12 -m venv .venv
# .venv/bin/pip install -r requirements.txt

.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
# Linux/macOS: .venv/bin/python -m uvicorn backend.main:app --reload --port 8000
```

В активированном окружении выполни проверку.

```bash
python -m pytest -q
ruff check . && ruff format --check .
```

Фронтенд запускается во втором терминале из корня проекта.

```bash
cd frontend
npm ci
npm run lint
npm run format:check
npm run build
npm run dev
```

Открой адрес, напечатанный Vite. Для первого запуска создай курс, затем
задачу. По умолчанию данные записываются в studyflow.db в рабочем каталоге.
Для другой базы задай DATABASE_URL перед запуском Python.
Для другого адреса сервера укажи API_TARGET в frontend/.env.local.
Документация API доступна на http://127.0.0.1:8000/docs.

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
- [docs/report_LR5.md](docs/report_LR5.md) — отчёт по ЛР5. [16 вопросов к защите](docs/questions_LR5.md).
- [docs/questions_LR6.md](docs/questions_LR6.md) — ответы на 16 контрольных вопросов.


## Инструменты ЛР5

В OpenCode проверь `opencode --version`, `opencode models` и `opencode debug config`. Для VS Code нужны расширения `sst-dev.opencode` и `Continue.continue`. Команда OpenCode в редакторе открывает терминал и запускает `opencode` из PATH.

[Профиль Continue](.continue/config.yaml) рассчитан на локальный Ollama. На подготовленном компьютере после остановки контейнера выполни `docker start studyflow-ollama`. Для проверки списка моделей используй `docker exec studyflow-ollama ollama list`. Остановить сервис можно командой `docker stop studyflow-ollama`.

На другом компьютере с Ollama загрузи `ollama pull qwen3:1.7b` и `ollama pull qwen2.5-coder:1.5b`. В локальной конфигурации Continue выбери модели из раздела models профиля. Существующие настройки сохрани. Для работы самого трекера модели и расширения не нужны.

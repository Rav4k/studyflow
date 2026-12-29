# Проверки перед слиянием

Локальный прогон и задание check используют [один скрипт](../scripts/check.sh). Настройки пайплайна находятся в [.github/workflows/ci.yml](../.github/workflows/ci.yml). События запуска — push в main, master или feature/deploy, pull request и ручной запуск. Репозиторий нужен только на чтение.

## Как повторить

Подготовь Python 3.11, Node 22 и Git Bash. В Windows создай окружение через `py -3.11 -m venv .venv` и активируй командой `source .venv/Scripts/activate`. В Linux используй `python3.11 -m venv .venv` и `source .venv/bin/activate`. Далее из корня проекта выполни команды в Bash.

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
(cd frontend && npm ci)
bash scripts/check.sh
```

| Этап | Условие успеха |
|---|---|
| Стиль | Ruff не находит нарушений и не предлагает переформатирование |
| Типы | npm run lint и npx tsc --noEmit завершаются с кодом 0. В этом проекте lint также вызывает TypeScript |
| Сервер | Весь набор pytest проходит, покрытие исполняемых строк backend без тестов не ниже 85% |
| Клиент | Проходят Vitest и сборка Vite |
| Контракт | Отдельный запуск test_contract.py проверяет HTTP-ответы, включая потерю БД |
| OpenAPI | openapi-spec-validator принимает docs/openapi.json |

При успехе GitHub Actions загружает спецификацию как openapi-spec. Задание build зависит от check. Оно создаёт временный ключ, тегирует образы SHA коммита, запускает Compose, проверяет импорт приложения и прогоняет smoke через оба порта. Публикация образов и выкладка пользователям не выполняются.

## Проверка сборки на тестовом томе

```bash
export COMPOSE_PROJECT_NAME=studyflow-lr8-check
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
docker compose up -d --build --wait --wait-timeout 120
docker compose exec -T api python -c "from backend.main import app; print(app.version)"
bash scripts/smoke.sh http://127.0.0.1:8000
bash scripts/smoke.sh http://127.0.0.1:8080
docker compose down
```

Проверка создаёт или повторно использует курс Studyflow smoke LR8. Тестовая задача получает уникальное имя и удаляется в блоке finally. Для рабочего хранилища достаточно запросов health и health/ready. Отказ БД моделируется только во временной базе pytest.

## Если проверка падает

1. Останови слияние. Зафиксируй SHA и первую команду, которая вернула ошибку.
2. Сравни версии Python, Node, Compose, списки зависимостей и переменные среды без вывода ключей. Повтори команду из чистого клона.
3. Для ошибки контракта сопоставь ответ с docs/openapi.json и добавь воспроизводящий тест. Для ошибки Docker проверь `docker compose ps`, последние записи журнала и доступ к тому.
4. После исправления повтори отдельный тест и весь сценарий. Новую проверку исходников сначала добавь в check.sh. Проверку образа добавь в build после запуска контейнеров и в локальную инструкцию.

При недоступности GitHub Actions можно запускать те же команды в локальном GitLab Runner или Jenkins. Если недоступен реестр образов, используй предварительно загруженные образы или локальный реестр. В ЛР8 выполнен локальный запуск на Windows и в Linux-контейнере. Облачный запуск и загрузка артефакта на GitHub не проводились.

# Проверки перед слиянием

Локальный прогон и задание check используют [один скрипт](../scripts/check.sh). Настройки пайплайна находятся в [.github/workflows/ci.yml](../.github/workflows/ci.yml). События запуска — push в main, master или feature/deploy, pull request и ручной запуск. Репозиторий нужен только на чтение.

## Как повторить

Для повторения проверки в CI подготовь Python 3.12, Node 22 и Git Bash. Локально также проверен Python 3.11. В Windows создай окружение через `py -3.12 -m venv .venv` и активируй командой `source .venv/Scripts/activate`. В Linux используй `python3.12 -m venv .venv` и `source .venv/bin/activate`. Далее из корня проекта выполни команды в Bash.

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
(cd frontend && npm ci)
bash scripts/check.sh
```

| Этап | Условие успеха |
|---|---|
| Стиль | Ruff не находит нарушений и не предлагает переформатирование |
| Типы | ESLint через npm run lint, Prettier через npm run format:check и отдельная проверка npx tsc --noEmit |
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

При недоступности GitHub Actions можно запускать те же команды в локальном GitLab Runner или Jenkins. Если недоступен реестр образов, используй предварительно загруженные образы или локальный реестр.

## Результаты GitHub Actions

В [публичном репозитории](https://github.com/Rav4k/studyflow) 29 декабря 2026 года выполнен [прогон № 1](https://github.com/Rav4k/studyflow/actions/runs/52623764767) для коммита [72b50d6](https://github.com/Rav4k/studyflow/commit/72b50d639ffae672d71c93dbfb07082b25a2c9af). Запуск вызван отправкой ветки feature/deploy. Оба задания завершились со статусом success.

| Задание | Что подтверждено журналом |
|---|---|
| [check](https://github.com/Rav4k/studyflow/actions/runs/52623764767/job/162844593709) | 54 теста pytest, 18 тестов Vitest, 28 контрактных проверок при отдельном запуске. Покрытие 99%, OpenAPI прошёл проверку |
| [build](https://github.com/Rav4k/studyflow/actions/runs/52623764767/job/162845052553) | Контейнеры API и Nginx получили healthy. Оба запуска smoke завершились успешно |

Архив openapi-spec (ID 18186558810) скачан из Actions. В нём один файл openapi.json размером 31 997 байт. Его содержимое побайтово совпало с docs/openapi.json в проверенном коммите. Контрольная сумма SHA-256 — `abd02b47bcb024b89badf22959c204ea7e1989fbd068453767075265b69f4960`.

Для проверки следующих версий открой [историю запусков](https://github.com/Rav4k/studyflow/actions/workflows/ci.yml), выбери нужный коммит и проверь оба задания. В первом прогоне GitHub предупредил о старой среде выполнения служебных действий. В следующей редакции workflow использованы версии v6 для checkout, setup-python, setup-node и upload-artifact. Для сборки самого клиента сохранён Node.js 22.


## Повторная сверка 30 декабря

Исходный [запуск исправленного workflow](https://github.com/Rav4k/studyflow/actions/runs/52624479862) для `1b971e7` завершился успешно. После сверки с курсом среда CI и образ API переведены на Python 3.12. В локальном прогоне `scripts/check.sh` прошли раздельные проверки ESLint, Prettier, TypeScript, тесты, сборка и проверка OpenAPI. В изолированном контейнере с Python 3.12.15 прошли 54 серверных теста. Проверки через API и Nginx завершились сообщением `SMOKE PASSED`.

Для текущего состояния ветки смотри [прогоны feature/deploy](https://github.com/Rav4k/studyflow/actions/workflows/ci.yml?query=branch%3Afeature%2Fdeploy) и сверяй идентификатор коммита.

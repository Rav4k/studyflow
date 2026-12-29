# Матрица ЛР8

Файлы относительно backend. Для краткости router — api/router.py, planner — services/planner.py, queries — repository/queries.py. Тесты расположены в backend/tests, tests и frontend/tests.

| FR | Реализация | Проверка | Результат |
|---|---|---|---|
| FR-001 | router:48, planner:65, queries:30 | test_paging, test_filters_and_order, planner.test.tsx | Серверная пагинация и фильтры |
| FR-002 | api/health.py, repository/database.py, observability.py | test_smoke.py, test_missing_database, test_internal_failure, test_request_logs | Живость, готовность, безопасная диагностика |
| FR-003 | router:34,42, planner:29,42 | test_courses, test_rejected_changes_rollback | Уникальность, 409 и откат |
| FR-004 | router:60, planner:56, `schemas/__init__.py`:63 | test_title, test_bad_input, test_create_edit_delete, planner.test.tsx | Название 1–200, срок необязателен, фокус на ошибке |
| FR-005 | router:66, planner:93 | test_deadlines | Повтор PATCH безопасен |
| FR-006 | router:84, planner:109, queries:56 | test_deadlines, planner.test.tsx | Сутки UTC, ближайшие сроки |
| FR-007 | router:66, planner:93, [форма](../frontend/src/components/TaskForm.tsx) | test_create_edit_delete, test_invalid_patch, planner.test.tsx | Правка, защита от неполной даты и снятие срока |
| FR-008 | queries:30, repository/database.py:13 | test_filters_and_order, http.test.ts | Подстрока с учётом кириллицы и буквального процента |
| FR-009 | Уведомления исключены | Не требуется | Won’t |
| FR-010 | router:72, planner:87 | test_examples, test_create_edit_delete | GET по UUID |
| FR-011 | router:78, planner:103, queries:51 | test_examples, page.test.tsx | Подтверждение, 204, повтор 404 |

Все десять требований Must имеют реализацию и тесты. Полей вне модели PRD не добавлено. Имена каталогов models и services сохранены по правилам проекта. В сравнении с ЛР6 изменены предел заголовка и обязательность срока, добавлены поиск, редактирование и удаление.

# Матрица трассируемости

Маршруты находятся в backend/api/router.py, правила — в backend/services/planner.py. Имена тестов ниже относятся к backend/tests/test_contract.py, если не указан другой файл.

| FR-ID | Операция | Реализация | Тест | Статус |
|---|---|---|---|---|
| FR-001 | GET /api/tasks | tasks → queries.tasks, TaskFilters, TaskTable | test_paging, test_errors, test_examples | Проверено |
| FR-002 | GET /api/health | health | tests/test_smoke.py, test_internal_failure | Проверено |
| FR-003 | GET и POST /api/courses | courses, add_course, TaskForm | test_courses, test_examples, test_errors | Проверено |
| FR-004 | POST /api/tasks | add_task, TaskCreate, TaskForm | test_deadlines, test_examples, test_errors | Проверено |
| FR-005 | PATCH /api/tasks/{task_id} | set_done, TaskUpdate, TaskTable | test_deadlines, test_examples, test_errors | Проверено |
| FR-006 | GET /api/summary | summary → queries.counts, TasksPage | test_deadlines, test_examples, test_errors | Проверено |
| FR-007 | Перенос срока | Нет | Нет | Should, отложено |
| FR-008 | Поиск | Нет | Нет | Could, отложено |
| FR-009 | Уведомления | Нет | Нет | Won’t, исключено |

Реализованы и покрыты тестами 6 из 6 Must. У FR-007, FR-008 и FR-009 нет реализации и тестов. Все семь операций имеют основание в PRD. Два самостоятельных действия FR-003 используют один ресурс.

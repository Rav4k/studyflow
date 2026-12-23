# Studyflow · REST API · OpenAPI 3.1.0

[Машиночитаемый контракт](openapi.json) задаёт схемы JSON, примеры и коды всех операций. Пути относительны к серверу. Идентификаторы создаются сервером (UUID v4). Поля тела обязательны, посторонние поля запрещены.

| FR | Метод и путь | Параметры или тело | Ответ | Ошибки |
|---|---|---|---|---|
| FR-002 | GET /api/health |  | 200 Health | 500 |
| FR-003 | POST /api/courses | CourseCreate | 201 Course | 400, 409, 422, 500 |
| FR-003 | GET /api/courses | limit, offset | 200 Course[] | 422, 500 |
| FR-004 | POST /api/tasks | TaskCreate | 201 Task | 400, 404, 422, 500 |
| FR-001 | GET /api/tasks | course_id, done, limit, offset | 200 Task[] | 404, 422, 500 |
| FR-005 | PATCH /api/tasks/{task_id} | task_id + TaskUpdate | 200 Task | 400, 404, 422, 500 |
| FR-006 | GET /api/summary | course_id | 200 Summary | 404, 422, 500 |

Для списков limit=20 (1–100), offset=0 (≥0), X-Total-Count считает все совпадения. В запросе done принимает true или false. Отсутствие фильтра означает все значения. Имя курса после обрезки содержит 1–60 символов, название задачи 1–120. Дата передаётся с зоной, секунды равны нулю, ответ в UTC. Входные схемы CourseCreate, TaskCreate и TaskUpdate совпадают по полям с примерами ниже.

## Ошибки

Пример ответа 404 — `{"detail":"Курс не найден","code":"course_not_found"}`. Клиент показывает detail и различает ошибки по code. Для задачи код task_not_found. Остальные коды — 400 invalid_json, 409 course_exists, 422 validation_failed, 500 internal_error. Служебные сведения остаются на сервере.

## Примеры обмена

UUID в примерах иллюстративны. При последовательном запуске нужно использовать идентификаторы из ответов POST.

### Проверить сервис

FR-002. Не обращается к БД.

```http
GET /api/health

HTTP 200
{"status":"ok"}
```

### Добавить курс

FR-003. Уникальное имя после обрезки пробелов.

```http
POST /api/courses
Content-Type: application/json

{"name":"Математика"}

HTTP 201
{"id":"62c446fc-68ae-4aeb-8857-2cf116930f5a","name":"Математика"}
```

### Получить курсы

FR-003. В порядке имени.

```http
GET /api/courses?limit=20&offset=0

HTTP 200
X-Total-Count: 1
[{"id":"62c446fc-68ae-4aeb-8857-2cf116930f5a","name":"Математика"}]
```

### Добавить задачу

FR-004. Срок с минутной точностью и зоной.

```http
POST /api/tasks
Content-Type: application/json

{"course_id":"62c446fc-68ae-4aeb-8857-2cf116930f5a","title":"Решить задачи","due_at":"2027-01-12T10:00:00Z"}

HTTP 201
{"id":"5d228175-03e4-4a00-9e61-785d33146a07","course_id":"62c446fc-68ae-4aeb-8857-2cf116930f5a","title":"Решить задачи","due_at":"2027-01-12T10:00:00Z","done":false}
```

### Получить задачи

FR-001. Фильтры совместны и необязательны. Сортировка по due_at, затем id, по возрастанию. Неизвестный курс даёт 404. За концом страницы возвращается пустой массив.

```http
GET /api/tasks?course_id=62c446fc-68ae-4aeb-8857-2cf116930f5a&done=false&limit=20&offset=0

HTTP 200
X-Total-Count: 1
[{"id":"5d228175-03e4-4a00-9e61-785d33146a07","course_id":"62c446fc-68ae-4aeb-8857-2cf116930f5a","title":"Решить задачи","due_at":"2027-01-12T10:00:00Z","done":false}]
```

### Отметить выполнение

FR-005. Устанавливает флаг, повтор безопасен.

```http
PATCH /api/tasks/5d228175-03e4-4a00-9e61-785d33146a07
Content-Type: application/json

{"done":true}

HTTP 200
{"id":"5d228175-03e4-4a00-9e61-785d33146a07","course_id":"62c446fc-68ae-4aeb-8857-2cf116930f5a","title":"Решить задачи","due_at":"2027-01-12T10:00:00Z","done":true}
```

### Получить сводку

FR-006. Все задачи курса или всей базы. Сегодня и просрочено учитывают только открытые задачи, границы дня в UTC.

```http
GET /api/summary?course_id=62c446fc-68ae-4aeb-8857-2cf116930f5a

HTTP 200
{"total":1,"completed":1,"today":0,"overdue":0}
```

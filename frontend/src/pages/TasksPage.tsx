import { useEffect, useState } from "react";
import * as api from "../api/client";
import type { Course, Mode, NewTask, Page, Status, Summary, Task } from "../api/types";
import TaskFilters from "../components/TaskFilters";
import TaskForm from "../components/TaskForm";
import TaskTable from "../components/TaskTable";
import { EmptyState, ErrorState, LoadingState, PartialState } from "../components/States";

type Load<T> = T | "error" | null;
const date = new Date().toLocaleDateString("ru", {
  weekday: "long",
  day: "numeric",
  month: "long",
});

export default function TasksPage() {
  const [course, setCourse] = useState("");
  const [status, setStatus] = useState<Status>("");
  const [page, setPage] = useState(0);
  const [version, setVersion] = useState(0);
  const [attempt, setAttempt] = useState(0);
  const [mode, setMode] = useState<Mode>();
  const [courses, setCourses] = useState<Load<Course[]>>(null);
  const [data, setData] = useState<Load<Page<Task>>>(null);
  const [summary, setSummary] = useState<Load<Summary>>(null);
  const [pending, setPending] = useState(false);
  const [failed, setFailed] = useState(false);
  const refresh = () => setVersion((v) => v + 1);

  useEffect(() => {
    const { signal, abort } = createRequest();
    api
      .courses(signal)
      .then((items) => {
        if (!signal.aborted) setCourses(items);
      })
      .catch(() => {
        if (!signal.aborted) setCourses("error");
      });
    return abort;
  }, [version]);

  useEffect(() => {
    const { signal, abort } = createRequest();
    setSummary(null);
    api
      .summary(course, signal)
      .then((value) => {
        if (!signal.aborted) setSummary(value);
      })
      .catch(() => {
        if (!signal.aborted) setSummary("error");
      });
    return abort;
  }, [course, version, attempt]);

  useEffect(() => {
    const { signal, abort } = createRequest();
    setData(null);
    api
      .tasks(course, status, page, signal)
      .then((result) => {
        if (signal.aborted) return;
        if (!result.items.length && page) setPage(page - 1);
        else setData(result);
      })
      .catch(() => {
        if (!signal.aborted) setData("error");
      });
    return abort;
  }, [course, status, page, version]);

  function filter(id: string, value: Status) {
    setCourse(id);
    setStatus(value);
    setPage(0);
  }

  async function save(value: string | NewTask) {
    const id =
      typeof value === "string"
        ? (await api.addCourse(value)).id
        : (await api.addTask(value)).course_id;
    setMode(undefined);
    filter(id, "");
    setCourses(null);
    refresh();
  }

  async function toggle(task: Task) {
    setPending(true);
    try {
      await api.setDone(task.id, !task.done);
    } catch {
      setFailed(true);
    } finally {
      setPending(false);
      refresh();
    }
  }

  function results() {
    if (courses === "error" || data === "error") {
      return (
        <ErrorState
          text="Не удалось загрузить задачи"
          retry={() => {
            setCourses(null);
            refresh();
          }}
        />
      );
    }
    if (!courses || !data) return <LoadingState />;
    if (!data.items.length) {
      const first = !courses.length;
      const filtered = !first && Boolean(status);
      return (
        <EmptyState
          first={first}
          filtered={filtered}
          action={() => (filtered ? filter("", "") : setMode(first ? "course" : "task"))}
        />
      );
    }
    return (
      <TaskTable
        data={data}
        courses={courses}
        page={page}
        pending={pending}
        go={setPage}
        toggle={toggle}
      />
    );
  }

  return (
    <>
      <div className="top">
        <header className="wrap">
          <div className="brand">
            <svg aria-hidden="true" width="36" height="36" viewBox="0 0 36 36">
              <rect width="36" height="36" rx="11" fill="#125444" />
              <path
                d="M7 13l11-5 11 5-11 5zM7 18l11 5 11-5M7 23l11 5 11-5"
                fill="none"
                stroke="#d6fa9b"
                strokeWidth="2.2"
                strokeLinejoin="round"
                strokeLinecap="round"
              />
            </svg>
            studyflow
          </div>
          <span className="date">{date}</span>
          <button onClick={() => setMode("course")}>＋ Новый курс</button>
        </header>
      </div>
      <main className="wrap">
        <header className="title">
          <h1>Мои задачи</h1>
          <button
            className="primary"
            disabled={!Array.isArray(courses) || !courses.length}
            onClick={() => setMode("task")}
          >
            ＋ Новая задача
          </button>
        </header>
        <section className="summary" aria-label="Сводка по выбранным курсам">
          {summary && summary !== "error" ? (
            <dl>
              <div>
                <dt>Всего задач</dt>
                <dd>{summary.total}</dd>
              </div>
              <div>
                <dt>Сегодня (UTC)</dt>
                <dd>{summary.today}</dd>
              </div>
              <div>
                <dt>Просрочено</dt>
                <dd>{summary.overdue}</dd>
              </div>
              <div>
                <dt>Выполнено</dt>
                <dd>{summary.completed}</dd>
              </div>
            </dl>
          ) : (
            <PartialState failed={summary === "error"} retry={() => setAttempt((v) => v + 1)} />
          )}
        </section>
        <section className="list" aria-label="Список задач">
          <TaskFilters
            courses={Array.isArray(courses) ? courses : []}
            course={course}
            status={status}
            change={filter}
          />
          {failed && (
            <ErrorState
              text="Не удалось обновить статус. Проверь список."
              retry={() => {
                setFailed(false);
                refresh();
              }}
            />
          )}
          {results()}
        </section>
        {mode && (
          <TaskForm
            mode={mode}
            courses={Array.isArray(courses) ? courses : []}
            course={course}
            save={save}
            close={() => setMode(undefined)}
          />
        )}
      </main>
    </>
  );
}

function createRequest() {
  const controller = new AbortController();
  return { signal: controller.signal, abort: () => controller.abort() };
}

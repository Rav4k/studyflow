import { useEffect, useState } from "react";
import * as api from "../api/client";
import { loadCourses, pageSize, type Filters, type NewTask, type Task } from "../api/planner";

// Запросы завершаются независимо. Отмена не должна затереть свежую выборку.
function useLoad<T>(load: (signal: AbortSignal) => Promise<T>, deps: unknown[]) {
  const [result, setResult] = useState<{ value?: T; error?: string }>({});
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    setResult({});
    load(signal)
      .then((value) => {
        if (!signal.aborted) setResult({ value });
      })
      .catch((error) => {
        if (!signal.aborted) setResult({ error: error.message || "Нет связи с сервером" });
      });
    return () => controller.abort();
  }, deps);
  return result;
}

export type Dialog = { mode: "course" | "new" } | { mode: "edit" | "delete"; task: Task };

function useLists(filters: Filters, page: number, version: number) {
  const course_id = filters.course_id;
  const [attempt, setAttempt] = useState(0);
  const courses = useLoad(loadCourses, [version]);
  const list = useLoad(
    (signal) => api.getTasks({ ...filters, limit: pageSize, offset: page * pageSize }, signal),
    [filters, page, version],
  );
  const info = useLoad(
    async (signal) => {
      const [stats, next] = await Promise.all([
        api.getSummary({ course_id }, signal),
        api.getTasks({ course_id, status: "upcoming", limit: 3 }, signal),
      ]);
      return { stats: stats.data, next: next.data };
    },
    [course_id, version, attempt],
  );
  return {
    courses: courses.value ?? [],
    list: list.value,
    loading: !courses.value || !list.value,
    error: courses.error || list.error,
    overview: { ...info.value, failed: Boolean(info.error), retry: () => setAttempt((v) => v + 1) },
  };
}

export function usePlanner() {
  const [version, setVersion] = useState(0);
  const [page, go] = useState(0);
  const [filters, setFilters] = useState<Filters>({});
  const reload = () => setVersion((v) => v + 1);
  const change = (next: Filters) => {
    setFilters(next);
    go(0);
  };
  const lists = useLists(filters, page, version);
  useEffect(() => {
    if (lists.list && page && !lists.list.data.length)
      go(Math.max(0, Math.ceil(lists.list.total / pageSize) - 1));
  }, [lists.list, page]);

  const actions = useActions(change, reload);
  return { ...lists, ...actions, filters, change, page, go };
}

function useActions(change: (next: Filters) => void, reload: () => void) {
  const [dialog, open] = useState<Dialog>();
  const [pending, setPending] = useState(false);
  const [problem, setProblem] = useState("");
  const refresh = () => {
    setProblem("");
    reload();
  };

  async function save(value: string | NewTask) {
    if (typeof value === "string")
      change({ course_id: (await api.postCourses({ name: value })).data.id });
    else if (dialog?.mode === "edit") await api.patchTasks(dialog.task.id, value);
    else {
      await api.postTasks(value);
      change({ course_id: value.course_id });
    }
    open(undefined);
    refresh();
  }

  async function action(task: Task, kind: "toggle" | "edit" | "delete") {
    setPending(true);
    setProblem("");
    try {
      if (kind === "edit") open({ mode: "edit", task: (await api.getTask(task.id)).data });
      else {
        if (kind === "delete") await api.deleteTask(task.id);
        else await api.patchTasks(task.id, { done: !task.done });
        open(undefined);
        refresh();
      }
    } catch (reason) {
      setProblem(reason instanceof Error ? reason.message : "Нет связи с сервером");
      open(undefined);
    } finally {
      setPending(false);
    }
  }
  return { dialog, open, pending, problem, refresh, save, action };
}

import type { ApiError, Course, NewTask, Page, Status, Summary, Task } from "./types";

export const pageSize = 20;

async function request<T>(path: string, init?: RequestInit) {
  const response = await fetch("/api" + path, init);
  const data = await response.json().catch(() => null);
  if (!response.ok || data === null) {
    const problem = data as ApiError | null;
    throw new Error(problem?.detail || "Сервер недоступен");
  }
  return { data: data as T, total: Number(response.headers.get("X-Total-Count")) };
}

async function write<T>(path: string, body: object, method = "POST") {
  const result = await request<T>(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return result.data;
}

export async function courses(signal: AbortSignal) {
  const all: Course[] = [];
  while (true) {
    const { data, total } = await request<Course[]>("/courses?limit=100&offset=" + all.length, {
      signal,
    });
    all.push(...data);
    if (!data.length || all.length >= total) return all;
  }
}

export async function tasks(
  course: string,
  status: Status,
  page: number,
  signal: AbortSignal,
): Promise<Page<Task>> {
  const params = new URLSearchParams({ limit: String(pageSize), offset: String(page * pageSize) });
  if (course) params.set("course_id", course);
  if (status) params.set("done", status);
  const { data, total } = await request<Task[]>("/tasks?" + params, { signal });
  return { items: data, total };
}

export async function summary(course: string, signal: AbortSignal) {
  const path = "/summary" + (course ? "?course_id=" + course : "");
  return (await request<Summary>(path, { signal })).data;
}

export const addCourse = (name: string) => write<Course>("/courses", { name });
export const addTask = (task: NewTask) => write<Task>("/tasks", task);
export const setDone = (id: string, done: boolean) =>
  write<Task>("/tasks/" + id, { done }, "PATCH");

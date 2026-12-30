import type { components } from "./types";

const base = (import.meta.env.VITE_API_URL || "/api").replace(/\/$/, "");
export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public field?: string,
  ) {
    super(message);
  }
}

function problem(status: number, error: components["schemas"]["Error"] | null) {
  const detail = error?.detail || "";
  const parts = /^(name|title|course_id|due_at): (.+)$/.exec(detail);
  const fields: Record<string, string> = { course_exists: "name", course_not_found: "course_id" };
  const code = error?.code || "network";
  const fallback =
    status === 404 ? "Не найдено" : status === 422 ? "Проверь данные" : "Нет связи с сервером";
  return new ApiError(status, code, parts?.[2] || detail || fallback, parts?.[1] || fields[code]);
}

interface Options {
  signal?: AbortSignal;
  body?: object;
  query?: Record<string, unknown>;
}

export async function request<T>(method: string, path: string, { body, query, signal }: Options) {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== undefined && value !== "") params.set(key, String(value));
  }
  const controller = new AbortController();
  const cancel = () => controller.abort();
  if (signal?.aborted) cancel();
  signal?.addEventListener("abort", cancel, { once: true });
  const timer = setTimeout(cancel, 10000);
  try {
    const url = base + path.replace(/^\/api\//, "/") + (params.size ? "?" + params : "");
    const response = await fetch(url, {
      method,
      signal: controller.signal,
      body: JSON.stringify(body),
      headers: body && { "Content-Type": "application/json" },
    });
    const data = response.status === 204 ? undefined : await response.json().catch(() => null);
    if (!response.ok || data === null) throw problem(response.status, data);
    return { data: data as T, total: Number(response.headers.get("X-Total-Count")) };
  } catch (reason) {
    if (reason instanceof ApiError || signal?.aborted) throw reason;
    throw new ApiError(0, "network", "Нет связи с сервером");
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener("abort", cancel);
  }
}

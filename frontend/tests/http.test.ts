import { afterEach, expect, it, vi } from "vitest";
import { getTasks, deleteTask, postTasks } from "../src/api/client";

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

it("FR-001 передаёт серверу страницу, поиск и фильтр", async () => {
  const fetcher = vi
    .fn()
    .mockResolvedValue(new Response("[]", { headers: { "X-Total-Count": "27" } }));
  vi.stubGlobal("fetch", fetcher);
  expect((await getTasks({ limit: 20, offset: 20, status: "done", q: "a b" })).total).toBe(27);
  expect(fetcher.mock.calls[0][0]).toBe("/api/tasks?limit=20&offset=20&status=done&q=a+b");
});

it("FR-011 понимает удаление без тела и 404", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(new Response("{}", { status: 404 })),
  );
  expect((await deleteTask("a")).data).toBeUndefined();
  await expect(deleteTask("a")).rejects.toMatchObject({ status: 404, message: "Не найдено" });
});

it("FR-004 связывает ошибку 422 с полем", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          detail: "title: проверь название",
          code: "validation_failed",
        }),
        { status: 422 },
      ),
    ),
  );
  await expect(postTasks({ title: "Задача", course_id: "a" })).rejects.toMatchObject({
    status: 422,
    field: "title",
    message: "проверь название",
  });
});

it("отменяет зависший запрос через 10 секунд", async () => {
  vi.useFakeTimers();
  vi.stubGlobal(
    "fetch",
    vi.fn(
      (_url, init: RequestInit) =>
        new Promise((_resolve, reject) =>
          init.signal?.addEventListener("abort", () => reject(new Error("abort"))),
        ),
    ),
  );
  const failure = expect(getTasks({})).rejects.toMatchObject({ message: "Нет связи с сервером" });
  await vi.advanceTimersByTimeAsync(10000);
  await failure;
});

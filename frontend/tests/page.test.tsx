import "./setup";
import { fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import TasksPage from "../src/pages/TasksPage";

afterEach(() => vi.unstubAllGlobals());

function stubServer(mode: "ok" | "error" | "partial") {
  const mock = vi.fn(async (path: string) => {
    if (mode === "error" || (mode === "partial" && path.includes("summary"))) throw new TypeError();
    const data = path.includes("summary")
      ? { total: 1, today: 0, completed: 0, overdue: 0 }
      : path.includes("courses")
        ? [{ name: "Физика", id: "c" }]
        : path.includes("upcoming")
          ? []
          : [{ title: "Закон Ома", id: "a", course_id: "c", due_at: null, done: false }];
    return new Response(JSON.stringify(data), { headers: { "X-Total-Count": "1" } });
  });
  vi.stubGlobal("fetch", mock);
  return mock;
}

it("FR-001 сохраняет таблицу при недоступной сводке", async () => {
  stubServer("partial");
  render(<TasksPage />);
  expect(await screen.findByText("Сводка недоступна")).toBeTruthy();
  expect(await screen.findByText("Закон Ома")).toBeTruthy();
});

it("FR-001 повторная загрузка восстанавливает список при возвращении сервера", async () => {
  stubServer("error");
  render(<TasksPage />);
  const error = await screen.findByRole("alert");
  stubServer("ok");
  fireEvent.click(within(error).getByText("Повторить"));
  expect(await screen.findByRole("table")).toBeTruthy();
});

it("FR-011 отмена удаления не отправляет DELETE", async () => {
  const mock = stubServer("ok");
  render(<TasksPage />);
  fireEvent.click(await screen.findByRole("button", { name: "Удалить Закон Ома" }));
  fireEvent.click(screen.getByText("Отмена"));
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(mock.mock.calls.every(([url]) => !url.includes("/tasks/a"))).toBe(true);
});

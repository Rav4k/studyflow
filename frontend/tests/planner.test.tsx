import "./setup";
import { fireEvent, render, screen, within } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import TaskTable from "../src/components/TaskTable";
import TaskForm from "../src/components/TaskForm";
import TaskFilters from "../src/components/TaskFilters";
import Overview from "../src/components/Overview";
import { ApiError } from "../src/api/http";

const courses = [{ name: "Физика", id: "c" }];
const task = { id: "a", course_id: "c", title: "Закон Ома", done: false, due_at: null };
const table = {
  items: [task],
  total: 1,
  page: 0,
  courses,
  pending: false,
  filtered: false,
  loading: false,
  retry: vi.fn(),
  empty: vi.fn(),
  go: vi.fn(),
  edit: vi.fn(),
  remove: vi.fn(),
  toggle: vi.fn(),
};

it("FR-001 показывает данные и правильный элемент для изменения", () => {
  render(<TaskTable {...table} />);
  expect(screen.getByText("Без срока")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Изменить Закон Ома" }));
  expect(table.edit).toHaveBeenCalledWith(task);
});

it("FR-001 различает загрузку, пустую выборку и сетевую ошибку", () => {
  const view = render(<TaskTable {...table} loading items={[]} />);
  expect(screen.getByText("Загружаем задачи…")).toBeTruthy();
  view.rerender(<TaskTable {...table} items={[]} />);
  expect(screen.getByText("Здесь пока нет задач")).toBeTruthy();
  view.rerender(<TaskTable {...table} error="Нет связи с сервером" />);
  fireEvent.click(screen.getByRole("button", { name: "Повторить" }));
  expect(table.retry).toHaveBeenCalledOnce();
});

it("FR-001 передаёт курс и статус, сохраняя поисковую строку", () => {
  const change = vi.fn();
  render(<TaskFilters courses={courses} filters={{ q: "ом" }} change={change} />);
  fireEvent.change(screen.getByRole("combobox"), { target: { value: "c" } });
  expect(change).toHaveBeenCalledWith({ course_id: "c", q: "ом" });
  fireEvent.click(screen.getByText("Выполнено"));
  expect(change).toHaveBeenCalledWith({ status: "done", q: "ом" });
});

it("FR-004 не отправляет пустое название и связывает серверную ошибку с полем", async () => {
  const save = vi
    .fn()
    .mockRejectedValue(new ApiError(422, "validation_failed", "Проверь название", "title"));
  render(<TaskForm courses={courses} save={save} close={vi.fn()} />);
  const submit = screen.getByText("Добавить задачу");
  fireEvent.click(submit);
  expect(save).not.toHaveBeenCalled();
  expect(screen.getByRole("alert").textContent).toContain("200");
  const field = screen.getByRole("textbox");
  fireEvent.change(field, { target: { value: "Домашняя работа" } });
  submit.focus();
  fireEvent.click(submit);
  const error = await screen.findByText("Проверь название");
  expect(field.getAttribute("aria-describedby")).toBe(error.id);
  expect(document.activeElement).toBe(field);
  expect(save).toHaveBeenCalledWith({ title: "Домашняя работа", course_id: "c", due_at: null });
});

it("FR-007 отличает незавершённый ввод даты от намеренного снятия срока", () => {
  const save = vi.fn();
  render(
    <TaskForm
      courses={courses}
      task={{ ...task, due_at: "2030-07-14T12:15:00Z" }}
      save={save}
      close={vi.fn()}
    />,
  );
  const due = screen.getByLabelText<HTMLInputElement>("Срок сдачи");
  fireEvent.change(due, { target: { value: "" } });
  // В jsdom нет отдельных сегментов даты. При пропуске дня браузер выставляет badInput.
  const partial = vi.spyOn(due.validity, "badInput", "get").mockReturnValue(true);
  fireEvent.click(screen.getByText("Сохранить"));
  expect(save).not.toHaveBeenCalled();
  expect(document.activeElement).toBe(due);
  expect(due.getAttribute("aria-describedby")).toBe(screen.getByRole("alert").id);
  partial.mockRestore();
  fireEvent.click(screen.getByText("Сохранить"));
  expect(save).toHaveBeenCalledWith({ title: task.title, course_id: "c", due_at: null });
});

it("FR-006 отображает итог по курсу независимо от страницы", () => {
  render(
    <Overview
      stats={{ total: 50, completed: 11, overdue: 3, today: 2 }}
      next={[{ ...task, due_at: "2030-01-01T10:00:00Z" }]}
      failed={false}
      retry={vi.fn()}
    />,
  );
  const stats = within(screen.getByRole("region", { name: /Сводка/ }));
  expect(stats.getAllByRole("definition").map((e) => e.textContent)).toEqual([
    "50",
    "2",
    "3",
    "11",
  ]);
  expect(screen.getByText("Закон Ома")).toBeTruthy();
});

it("FR-001 переходит на вторую страницу из 21 задачи", () => {
  render(<TaskTable {...table} total={21} />);
  fireEvent.click(screen.getByLabelText("Вперёд"));
  expect(table.go).toHaveBeenCalledWith(1);
});

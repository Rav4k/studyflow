import type { Course, Page, Task } from "../api/types";
import { pageSize } from "../api/client";

interface Props {
  data: Page<Task>;
  courses: Course[];
  page: number;
  pending: boolean;
  go: (page: number) => void;
  toggle: (task: Task) => void;
}

const format = new Intl.DateTimeFormat("ru", {
  day: "numeric",
  month: "short",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
});

export default function TaskTable({ data, courses, page, pending, go, toggle }: Props) {
  const pages = Math.ceil(data.total / pageSize);
  const names = new Map(courses.map((c) => [c.id, c.name]));
  return (
    <>
      <table aria-label="Учебные задачи">
        <thead>
          <tr>
            {["Задача", "Курс", "Срок сдачи", "Статус"].map((h) => (
              <th key={h} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.items.map((task) => {
            const late = !task.done && Date.parse(task.due_at) < Date.now();
            const state = task.done ? "done" : late ? "late" : "open";
            return (
              <tr key={task.id} className={state}>
                <td>
                  <label>
                    <input
                      type="checkbox"
                      checked={task.done}
                      disabled={pending}
                      onChange={() => toggle(task)}
                    />
                    <span>{task.title}</span>
                  </label>
                </td>
                <td data-label="Курс">{names.get(task.course_id)}</td>
                <td data-label="Срок">
                  <time dateTime={task.due_at}>{format.format(new Date(task.due_at))}</time>
                </td>
                <td data-label="Статус">
                  <span className="badge">
                    {task.done ? "Сдано" : late ? "Просрочено" : "В работе"}
                  </span>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <footer>
        <span>
          {page * pageSize + 1}–{page * pageSize + data.items.length} из {data.total}
        </span>
        <div>
          <button disabled={!page} aria-label="Назад" onClick={() => go(page - 1)}>
            ‹
          </button>
          {page + 1} / {pages}
          <button disabled={page + 1 >= pages} aria-label="Вперёд" onClick={() => go(page + 1)}>
            ›
          </button>
        </div>
      </footer>
    </>
  );
}

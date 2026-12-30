import type { Course, Task } from "../api/planner";
import { pageSize } from "../api/planner";
import { EmptyState, ErrorState, LoadingState } from "./States";
import { Badge, Button } from "./ui";
import { deadline } from "../dates";

interface Props {
  items: Task[];
  total: number;
  courses: Course[];
  page: number;
  pending: boolean;
  loading: boolean;
  error?: string;
  filtered: boolean;
  retry: () => void;
  empty: () => void;
  go: (page: number) => void;
  toggle: (task: Task) => void;
  edit: (task: Task) => void;
  remove: (task: Task) => void;
}

function Row({
  task,
  course,
  pending,
  toggle,
  edit,
  remove,
}: { task: Task; course?: string } & Pick<Props, "pending" | "toggle" | "edit" | "remove">) {
  const late = task.due_at && Date.parse(task.due_at) < Date.now();
  const tone = task.done ? "success" : late ? "danger" : task.due_at ? "info" : "warning";
  return (
    <tr className={task.done ? "done" : ""}>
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
      <td data-label="Курс">{course}</td>
      <td data-label="Срок">
        {task.due_at ? <time dateTime={task.due_at}>{deadline(task.due_at)}</time> : "—"}
      </td>
      <td data-label="Статус">
        <Badge tone={tone}>
          {task.done ? "Сдано" : late ? "Просрочено" : task.due_at ? "В работе" : "Без срока"}
        </Badge>
      </td>
      <td className="row-actions">
        <Button
          size="sm"
          title="Изменить"
          aria-label={"Изменить " + task.title}
          disabled={pending}
          onClick={() => edit(task)}
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M4 20l5-1 12-12-4-4L5 15zM14 6l4 4" />
          </svg>
        </Button>
        <Button
          size="sm"
          title="Удалить"
          aria-label={"Удалить " + task.title}
          disabled={pending}
          onClick={() => remove(task)}
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7m4-7v7" />
          </svg>
        </Button>
      </td>
    </tr>
  );
}

export default function TaskTable(props: Props) {
  const { items, courses, page, total, go, edit, toggle, remove, pending } = props;
  if (props.error) return <ErrorState text={props.error} retry={props.retry} />;
  if (props.loading) return <LoadingState />;
  if (!items.length)
    return <EmptyState first={!courses.length} filtered={props.filtered} action={props.empty} />;
  const pages = Math.ceil(total / pageSize);
  const names = new Map(courses.map((c) => [c.id, c.name]));
  return (
    <>
      <table aria-label="Учебные задачи">
        <thead>
          <tr>
            {["Задача", "Курс", "Срок сдачи", "Статус", "Действия"].map((h) => (
              <th key={h} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.map((task) => (
            <Row
              key={task.id}
              course={names.get(task.course_id)}
              {...{ task, pending, toggle, edit, remove }}
            />
          ))}
        </tbody>
      </table>
      <footer>
        <span>
          {page * pageSize + 1}–{page * pageSize + items.length} из {total}
        </span>
        <div>
          <Button size="sm" disabled={!page} aria-label="Назад" onClick={() => go(page - 1)}>
            ‹
          </Button>
          {page + 1} / {pages}
          <Button
            size="sm"
            disabled={page + 1 >= pages}
            aria-label="Вперёд"
            onClick={() => go(page + 1)}
          >
            ›
          </Button>
        </div>
      </footer>
    </>
  );
}

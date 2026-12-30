import { useEffect, useRef, useState, type FormEvent } from "react";
import type { Course, NewTask, Task } from "../api/planner";
import { ApiError } from "../api/http";
import { localTime } from "../dates";
import { Button, Input, Modal, Select } from "./ui";

interface Props {
  courses: Course[];
  course?: string;
  task?: Task;
  isCourse?: boolean;
  close: () => void;
  save: (value: string | NewTask) => Promise<void>;
}

function values(form: HTMLFormElement, isCourse: boolean) {
  const data = new FormData(form);
  const name = String(data.get("name") ?? "").trim();
  const limit = isCourse ? 60 : 200;
  if (!name || [...name].length > limit) {
    throw new ApiError(422, "validation_failed", "Введи от 1 до " + limit + " символов", "name");
  }
  if (isCourse) return name;
  const due = form.querySelector<HTMLInputElement>('input[name="due"]')!;
  const raw = due.value;
  const date = new Date(raw);
  // Незавершённый ввод и снятие срока дают одинаковое пустое value.
  if (
    due.validity.badInput ||
    (raw &&
      (!Number.isFinite(date.getTime()) ||
        date.getSeconds() ||
        date.getMilliseconds() ||
        localTime(date.toISOString()) !== raw))
  ) {
    throw new ApiError(422, "validation_failed", "Проверь дату и время", "due_at");
  }
  return {
    title: name,
    course_id: String(data.get("course")),
    due_at: raw ? date.toISOString().replace(".000Z", "Z") : null,
  };
}

// FR-003, FR-004, FR-007. Один диалог для создания и правки.
export default function TaskForm(props: Props) {
  const { task, isCourse = false, close, save } = props;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<ApiError>();
  const form = useRef<HTMLFormElement>(null);
  useEffect(() => {
    if (error?.field) form.current?.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus();
  }, [error]);
  const title = isCourse ? "Новый курс" : task ? "Изменить задачу" : "Новая задача";
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    try {
      const body = values(event.currentTarget, isCourse);
      setBusy(true);
      await save(body);
    } catch (reason) {
      setError(
        reason instanceof ApiError ? reason : new ApiError(0, "network", "Нет связи с сервером"),
      );
      setBusy(false);
    }
  }
  return (
    <Modal open busy={busy} title={title} onClose={close}>
      <form
        ref={form}
        onSubmit={submit}
        noValidate
        aria-label={title}
        onChange={() => setError(undefined)}
      >
        <Input
          name="name"
          label="Название"
          required
          disabled={busy}
          defaultValue={task?.title}
          placeholder={isCourse ? "Например, математика" : "Например, защита ЛР7"}
          error={error?.field === "name" || error?.field === "title" ? error.message : undefined}
        />
        {!isCourse && <TaskFields {...props} busy={busy} error={error} />}
        {error && !error.field && (
          <span className="error" role="alert">
            {error.message}. Проверь список перед повтором.
          </span>
        )}
        <div className="actions">
          <Button disabled={busy} onClick={close}>
            Отмена
          </Button>
          <Button type="submit" variant="primary" loading={busy}>
            {isCourse ? "Добавить курс" : task ? "Сохранить" : "Добавить задачу"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}

function TaskFields({
  task,
  course,
  courses,
  busy,
  error,
}: Props & { busy: boolean; error?: ApiError }) {
  return (
    <>
      <Select
        label="Курс"
        name="course"
        required
        disabled={busy}
        error={error?.field === "course_id" ? error.message : undefined}
        defaultValue={task?.course_id || course || courses[0]?.id}
      >
        {courses.map((c) => (
          <option key={c.id} value={c.id}>
            {c.name}
          </option>
        ))}
      </Select>
      <Input
        label="Срок сдачи"
        type="datetime-local"
        name="due"
        disabled={busy}
        hint="Местное время. Можно оставить пустым."
        defaultValue={localTime(task?.due_at)}
        error={error?.field === "due_at" ? error.message : undefined}
      />
    </>
  );
}

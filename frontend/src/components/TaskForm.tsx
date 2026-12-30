import { useEffect, useRef, useState, type FormEvent } from "react";
import type { Course, Mode, NewTask } from "../api/types";
import { ValidationState } from "./States";

interface Props {
  mode: Mode;
  courses: Course[];
  course: string;
  close: () => void;
  save: (value: string | NewTask) => Promise<void>;
}

export default function TaskForm({ mode, courses, course, close, save }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState({ field: "", message: "" });
  const task = mode === "task";
  const limit = task ? 120 : 60;

  useEffect(() => {
    const dialog = ref.current!;
    dialog.showModal();
    dialog.querySelector("input")?.focus();
    return () => dialog.close();
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const data = new FormData(event.currentTarget);
    const name = String(data.get("name")).trim();
    const date = new Date(String(data.get("due")));
    if (!name || [...name].length > limit) {
      return setError({ field: "name", message: "Введи от 1 до " + limit + " символов" });
    }
    if (task && (!Number.isFinite(date.getTime()) || date.getSeconds() || date.getMilliseconds())) {
      return setError({ field: "due", message: "Укажи дату и время с точностью до минуты" });
    }
    setBusy(true);
    try {
      await save(
        task
          ? {
              title: name,
              course_id: String(data.get("course")),
              due_at: date.toISOString().replace(".000Z", "Z"),
            }
          : name,
      );
    } catch (reason) {
      const message =
        reason instanceof Error && !(reason instanceof TypeError)
          ? reason.message
          : "Нет связи с сервером";
      const duplicate = !task && message === "Такой курс уже есть";
      setError({
        field: duplicate ? "name" : "save",
        message: duplicate ? message : message + ". Перед повтором проверь список.",
      });
      setBusy(false);
    }
  }

  return (
    <dialog
      ref={ref}
      aria-labelledby="modal-heading"
      onCancel={(e) => (busy ? e.preventDefault() : close())}
    >
      <form onSubmit={submit} noValidate>
        <header>
          <h2 id="modal-heading">{task ? "Новая задача" : "Новый курс"}</h2>
          <button type="button" disabled={busy} onClick={close} aria-label="Закрыть">
            ×
          </button>
        </header>
        <label>
          Название
          <input
            name="name"
            required
            disabled={busy}
            placeholder={task ? "Например, защита ЛР6" : "Например, математика"}
            aria-invalid={error.field === "name"}
            aria-describedby={error.field === "name" ? "nameError" : undefined}
          />
        </label>
        {error.field === "name" && <ValidationState id="nameError" text={error.message} />}
        {task && (
          <>
            <label>
              Курс
              <select name="course" disabled={busy} defaultValue={course || courses[0]?.id}>
                {courses.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Срок сдачи по местному времени
              <input
                type="datetime-local"
                name="due"
                required
                disabled={busy}
                aria-invalid={error.field === "due"}
                aria-describedby={error.field === "due" ? "dueError" : undefined}
              />
            </label>
            {error.field === "due" && <ValidationState id="dueError" text={error.message} />}
          </>
        )}
        {error.field === "save" && <ValidationState id="saveError" text={error.message} />}
        <div className="actions">
          <button type="button" disabled={busy} onClick={close}>
            Отмена
          </button>
          <button className="primary" disabled={busy}>
            {busy ? "Сохранение…" : task ? "Добавить задачу" : "Добавить курс"}
          </button>
        </div>
      </form>
    </dialog>
  );
}

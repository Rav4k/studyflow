import type { Course, Status } from "../api/types";

interface Props {
  courses: Course[];
  course: string;
  status: Status;
  change: (course: string, status: Status) => void;
}

const statuses = [
  ["", "Все"],
  ["false", "В работе"],
  ["true", "Выполнено"],
] as const;

export default function TaskFilters({ courses, course, status, change }: Props) {
  return (
    <div className="filters">
      <select
        aria-label="Фильтр по курсу"
        value={course}
        onChange={(e) => change(e.target.value, status)}
      >
        <option value="">Все курсы</option>
        {courses.map((c) => (
          <option key={c.id} value={c.id}>
            {c.name}
          </option>
        ))}
      </select>
      <div className="tabs" role="group" aria-label="Статус">
        {statuses.map(([value, name]) => (
          <button key={value} aria-pressed={status === value} onClick={() => change(course, value)}>
            {name}
          </button>
        ))}
      </div>
    </div>
  );
}

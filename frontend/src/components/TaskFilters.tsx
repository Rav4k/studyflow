import type { Course, Filters } from "../api/planner";
import { Button, Input, Select } from "./ui";

interface Props {
  courses: Course[];
  filters: Filters;
  change: (filters: Filters) => void;
}

const statuses = [
  [undefined, "Все"],
  ["open", "В работе"],
  ["done", "Выполнено"],
  ["overdue", "Просрочено"],
] as const;

// FR-001, FR-008. Отбор и пагинацию выполняет сервер.
export default function TaskFilters({ courses, filters, change }: Props) {
  return (
    <div className="filters">
      <Select
        label="Курс"
        className="compact"
        value={filters.course_id ?? ""}
        onChange={(e) => change({ ...filters, course_id: e.target.value || undefined })}
      >
        <option value="">Все курсы</option>
        {courses.map((c) => (
          <option key={c.id} value={c.id}>
            {c.name}
          </option>
        ))}
      </Select>
      <Input
        label="Поиск по названию"
        className="compact"
        type="search"
        placeholder="Поиск по названию"
        value={filters.q ?? ""}
        maxLength={200}
        onChange={(e) => change({ ...filters, q: e.target.value })}
      />
      <div className="tabs" role="group" aria-label="Статус">
        {statuses.map(([value, name]) => (
          <Button
            key={name}
            aria-pressed={filters.status === value}
            onClick={() => change({ ...filters, status: value })}
          >
            {name}
          </Button>
        ))}
      </div>
    </div>
  );
}

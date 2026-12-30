import type { Summary, Task } from "../api/planner";
import { deadline } from "../dates";
import { PartialState } from "./States";
import { Card } from "./ui";

// FR-006. Сводка и ближайшие сроки не зависят от страницы списка.
export default function Overview({
  stats,
  next,
  failed,
  retry,
}: {
  stats?: Summary;
  next?: Task[];
  failed: boolean;
  retry: () => void;
}) {
  return (
    <>
      <Card className="summary" aria-label="Сводка по выбранным курсам">
        {stats ? (
          <dl>
            <div>
              <dt>Всего задач</dt>
              <dd>{stats.total}</dd>
            </div>
            <div>
              <dt>Сегодня (UTC)</dt>
              <dd>{stats.today}</dd>
            </div>
            <div>
              <dt>Просрочено</dt>
              <dd>{stats.overdue}</dd>
            </div>
            <div>
              <dt>Выполнено</dt>
              <dd>{stats.completed}</dd>
            </div>
          </dl>
        ) : (
          <PartialState failed={failed} retry={retry} />
        )}
      </Card>
      {next && next.length > 0 && (
        <Card className="upcoming" aria-label="Ближайшие сроки">
          <h2>Ближайшие сроки</h2>
          <ul>
            {next.map((task) => (
              <li key={task.id}>
                <time dateTime={task.due_at!}>{deadline(task.due_at!)}</time>
                <span title={task.title}>{task.title}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}
    </>
  );
}

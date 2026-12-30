import Header from "../components/Header";
import Overview from "../components/Overview";
import TaskFilters from "../components/TaskFilters";
import TaskForm from "../components/TaskForm";
import TaskTable from "../components/TaskTable";
import { ErrorState } from "../components/States";
import { Button, Card, Modal } from "../components/ui";
import { usePlanner } from "./usePlanner";

export default function TasksPage() {
  const p = usePlanner();
  const { filters, courses, dialog, open, list } = p;
  const filtered = Boolean(filters.status || filters.q || filters.course_id);
  const close = () => open(undefined);
  return (
    <>
      <Header add={() => open({ mode: "course" })} />
      <main className="wrap">
        <header className="title">
          <h1>Мои задачи</h1>
          <Button
            variant="primary"
            disabled={!courses.length}
            onClick={() => open({ mode: "new" })}
          >
            ＋ Новая задача
          </Button>
        </header>
        <Overview {...p.overview} />
        <Card className="list" aria-label="Список задач">
          <TaskFilters courses={courses} filters={filters} change={p.change} />
          {p.problem && <ErrorState text={p.problem} retry={p.refresh} />}
          <TaskTable
            courses={courses}
            items={list?.data ?? []}
            total={list?.total ?? 0}
            loading={p.loading}
            error={p.error}
            page={p.page}
            pending={p.pending}
            go={p.go}
            retry={p.refresh}
            filtered={filtered && courses.length > 0}
            empty={() =>
              !courses.length
                ? open({ mode: "course" })
                : filtered
                  ? p.change({})
                  : open({ mode: "new" })
            }
            toggle={(task) => p.action(task, "toggle")}
            edit={(task) => p.action(task, "edit")}
            remove={(task) => open({ mode: "delete", task })}
          />
        </Card>
        {dialog &&
          (dialog.mode === "delete" ? (
            <Modal open busy={p.pending} title="Удалить задачу?" onClose={close}>
              <p>«{dialog.task.title}» исчезнет из списка. Восстановить задачу будет нельзя.</p>
              <div className="actions">
                <Button data-initial disabled={p.pending} onClick={close}>
                  Отмена
                </Button>
                <Button
                  variant="danger"
                  loading={p.pending}
                  onClick={() => p.action(dialog.task, "delete")}
                >
                  Удалить
                </Button>
              </div>
            </Modal>
          ) : (
            <TaskForm
              courses={courses}
              course={filters.course_id}
              isCourse={dialog.mode === "course"}
              task={dialog.mode === "edit" ? dialog.task : undefined}
              close={close}
              save={p.save}
            />
          ))}
      </main>
    </>
  );
}

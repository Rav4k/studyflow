export function LoadingState() {
  return (
    <div className="notice" role="status">
      Загружаем задачи…
    </div>
  );
}

export function ErrorState({ retry, text }: { retry: () => void; text: string }) {
  return (
    <div className="notice" role="alert">
      {text}
      <button onClick={retry}>Повторить</button>
    </div>
  );
}

export function PartialState({ failed, retry }: { failed: boolean; retry: () => void }) {
  return (
    <div role="status" className="partial">
      {failed ? (
        <>
          Сводка недоступна <button onClick={retry}>Повторить</button>
        </>
      ) : (
        "Загружаем сводку…"
      )}
    </div>
  );
}

export function ValidationState({ text, id }: { text: string; id: string }) {
  return (
    <span className="error" id={id} role="alert">
      {text}
    </span>
  );
}

interface EmptyProps {
  first: boolean;
  filtered: boolean;
  action: () => void;
}

export function EmptyState({ first, filtered, action }: EmptyProps) {
  return (
    <div className="notice">
      <svg aria-hidden="true" width="56" height="56" viewBox="0 0 56 56" fill="none">
        <circle cx="28" cy="28" r="28" fill="#e1efe8" />
        <g stroke="#19604e" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
          <path d="M17 14h16l7 7v21H17z" fill="#fff" />
          <path d="M33 14v8h7M23 27h11M23 33h7" />
        </g>
      </svg>
      <strong>
        {first
          ? "Добавь первый курс"
          : filtered
            ? "Нет задач по этим фильтрам"
            : "Здесь пока нет задач"}
      </strong>
      <span>
        {first
          ? "После этого можно будет записать задание и срок сдачи."
          : filtered
            ? "Попробуй выбрать другой курс или статус."
            : "Добавь задание с датой сдачи, чтобы следить за сроком."}
      </span>
      <button onClick={action}>
        {first ? "Новый курс" : filtered ? "Сбросить фильтры" : "Новая задача"}
      </button>
    </div>
  );
}

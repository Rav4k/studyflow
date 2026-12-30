import { Button } from "./ui";

const date = new Date().toLocaleDateString("ru", {
  weekday: "long",
  day: "numeric",
  month: "long",
});

export default function Header({ add }: { add: () => void }) {
  return (
    <div className="top">
      <header className="wrap">
        <div className="brand">
          <svg aria-hidden="true" width="36" height="36" viewBox="0 0 36 36">
            <rect width="36" height="36" rx="11" fill="#125444" />
            <path
              d="M7 13l11-5 11 5-11 5zM7 18l11 5 11-5M7 23l11 5 11-5"
              fill="none"
              stroke="#d6fa9b"
              strokeWidth="2.2"
              strokeLinejoin="round"
              strokeLinecap="round"
            />
          </svg>
          studyflow
        </div>
        <span className="date">{date}</span>
        <Button onClick={add}>＋ Новый курс</Button>
      </header>
    </div>
  );
}

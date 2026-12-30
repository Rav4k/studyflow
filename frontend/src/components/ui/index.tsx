import { useEffect, useId, useRef, type ComponentPropsWithoutRef, type ReactNode } from "react";

type Native<Tag extends "button" | "select" | "input" | "section"> = Omit<
  ComponentPropsWithoutRef<Tag>,
  "style" | "size"
>;

interface ButtonProps extends Native<"button"> {
  variant?: "primary" | "secondary" | "danger";
  size?: "sm" | "md";
  loading?: boolean;
}

export function Spinner({
  label = "Загрузка",
  className = "",
}: {
  label?: string;
  className?: string;
}) {
  return <span className={`spinner ${className}`} role="status" aria-label={label} />;
}

export function Button({
  variant = "secondary",
  size = "md",
  loading,
  disabled,
  children,
  className = "",
  type = "button",
  ...props
}: ButtonProps) {
  return (
    <button
      {...props}
      type={type}
      className={`${variant} ${size} ${className}`}
      disabled={disabled || loading}
      aria-busy={loading}
    >
      {loading && <Spinner />}
      {children}
    </button>
  );
}

interface FieldProps {
  label: string;
  hint?: string;
  error?: string;
  id?: string;
  required?: boolean;
  className?: string;
}

function Field({
  label,
  hint,
  error,
  id,
  required,
  className = "",
  children,
}: FieldProps & {
  children: (props: {
    id: string;
    required?: boolean;
    "aria-invalid": boolean;
    "aria-describedby"?: string;
  }) => ReactNode;
}) {
  const local = useId();
  const key = id ?? local;
  return (
    <div className={`field ${className}`}>
      <label htmlFor={key}>
        {label}
        {required && <span aria-hidden="true"> *</span>}
      </label>
      {children({
        id: key,
        required,
        "aria-invalid": Boolean(error),
        "aria-describedby": error || hint ? key + "-note" : undefined,
      })}
      {(error || hint) && (
        <span
          id={key + "-note"}
          className={error ? "error" : "hint"}
          role={error ? "alert" : undefined}
        >
          {error || hint}
        </span>
      )}
    </div>
  );
}

export function Input({
  label,
  hint,
  error,
  id,
  required,
  className,
  ...props
}: FieldProps & Native<"input">) {
  return (
    <Field {...{ label, hint, error, id, required, className }}>
      {(attrs) => <input {...props} {...attrs} />}
    </Field>
  );
}

export function Select({
  label,
  hint,
  error,
  id,
  required,
  className,
  ...props
}: FieldProps & Native<"select">) {
  return (
    <Field {...{ label, hint, error, id, required, className }}>
      {(attrs) => <select {...props} {...attrs} />}
    </Field>
  );
}

export function Card({ className = "", ...props }: Native<"section">) {
  return <section className={`card ${className}`} {...props} />;
}

interface BadgeProps {
  tone: "info" | "success" | "warning" | "danger";
  children: ReactNode;
  className?: string;
}

export function Badge({ tone, children, className = "" }: BadgeProps) {
  return <span className={`badge ${tone} ${className}`}>{children}</span>;
}

interface ModalProps {
  open: boolean;
  title: string;
  onClose: () => void;
  busy?: boolean;
  children: ReactNode;
  className?: string;
}

export function Modal({ open, title, onClose, busy, children, className }: ModalProps) {
  const ref = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  useEffect(() => {
    const dialog = ref.current!;
    if (!open) return;
    dialog.showModal();
    dialog.querySelector<HTMLElement>("[data-initial],input")?.focus();
    return () => dialog.close();
  }, [open]);

  return (
    <dialog
      ref={ref}
      aria-labelledby={titleId}
      className={className}
      onCancel={(event) => {
        event.preventDefault();
        if (!busy) onClose();
      }}
      onClick={(event) => {
        if (!busy && event.target === event.currentTarget) onClose();
      }}
    >
      <div className="modal-body">
        <header>
          <h2 id={titleId}>{title}</h2>
          <Button size="sm" disabled={busy} onClick={onClose} aria-label="Закрыть">
            ×
          </Button>
        </header>
        {children}
      </div>
    </dialog>
  );
}

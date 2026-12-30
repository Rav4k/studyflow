import "./setup";
import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { Badge, Button, Card, Input, Modal, Select } from "../src/components/ui";

it("Button передаёт клик и блокирует повтор при disabled и loading", () => {
  const click = vi.fn();
  const draw = (disabled: boolean, loading: boolean) => (
    <Button disabled={disabled} loading={loading} onClick={click}>
      Далее
    </Button>
  );
  const view = render(draw(false, false));
  const button = screen.getByRole("button");
  fireEvent.click(button);
  view.rerender(draw(true, false));
  fireEvent.click(button);
  view.rerender(draw(false, true));
  fireEvent.click(button);
  expect(click).toHaveBeenCalledTimes(1);
  expect(button.getAttribute("aria-busy")).toBe("true");
  expect(screen.getByRole("status")).toBeTruthy();
});

it("Input связывает подпись, значение, подсказку и ошибку", () => {
  const change = vi.fn();
  const view = render(<Input label="Имя" defaultValue="А" onChange={change} hint="Курс" />);
  const field = screen.getByRole<HTMLInputElement>("textbox", { name: "Имя" });
  expect(field.value).toBe("А");
  fireEvent.change(field, { target: { value: "Б" } });
  expect(change).toHaveBeenCalledOnce();
  view.rerender(<Input label="Имя" error="Введите имя" />);
  expect(screen.getByRole("alert").id).toBe(field.getAttribute("aria-describedby"));
  expect(field.getAttribute("aria-invalid")).toBe("true");
});

it("Modal открывается, фокусирует поле, обрабатывает отмену и фон", () => {
  const close = vi.fn();
  const draw = (open: boolean) => (
    <Modal open={open} title="Курс" onClose={close}>
      <Input label="Название" />
    </Modal>
  );
  const view = render(draw(false));
  expect(screen.queryByRole("dialog")).toBeNull();
  view.rerender(draw(true));
  const dialog = screen.getByRole("dialog");
  expect(document.activeElement).toBe(screen.getByRole("textbox"));
  fireEvent(dialog, new Event("cancel", { cancelable: true }));
  fireEvent.click(dialog);
  expect(close).toHaveBeenCalledTimes(2);
  view.rerender(draw(false));
  expect(screen.queryByRole("dialog")).toBeNull();
});

it("Карточка, статус и выбор курса доступны по подписи", () => {
  render(
    <Card aria-label="Курсы">
      <Badge tone="success">Сдано</Badge>
      <Select label="Курс" disabled>
        <option>Физика</option>
      </Select>
    </Card>,
  );
  expect(screen.getByRole("region", { name: "Курсы" }).textContent).toContain("Сдано");
  expect(screen.getByRole<HTMLSelectElement>("combobox").disabled).toBe(true);
});

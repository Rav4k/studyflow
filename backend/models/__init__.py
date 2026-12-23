"""Таблицы курсов и задач (FR-001, FR-003–006)."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, false
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Общая схема Studyflow."""


class Course(Base):
    """Курс студента (FR-003)."""

    __tablename__ = "courses"
    __table_args__ = (CheckConstraint("length(trim(name)) BETWEEN 1 AND 60"),)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(60), nullable=False, unique=True)


class Task(Base):
    """Задание с дедлайном в UTC (FR-001, FR-004–006)."""

    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint("length(trim(title)) BETWEEN 1 AND 200"),
        CheckConstraint("done IN (0, 1)"),
        Index("ix_tasks_due", "due_at", "id"),
        Index("ix_tasks_course_due", "course_id", "due_at", "id"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    course_id: Mapped[UUID] = mapped_column(
        ForeignKey("courses.id", ondelete="RESTRICT"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    due_at: Mapped[datetime | None] = mapped_column(nullable=True)
    done: Mapped[bool] = mapped_column(nullable=False, default=False, server_default=false())

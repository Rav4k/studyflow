"""Точка входа FastAPI-приложения studyflow."""

from fastapi import FastAPI

from backend.api.router import router

app = FastAPI(
    title="studyflow",
    version="0.1.0",
    description="Учебный трекер дедлайнов — каркас проекта (ЛР5).",
)
app.include_router(router)

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.logger import logger
from app.routers import (
    comments,
    labels,
    projects,
    tasks,
    users,
)

app = FastAPI(
    title="TaskFlow API",
    description="REST API для управления задачами команды",
    version="1.0.0",
)

app.include_router(users.router)
app.include_router(projects.router)
app.include_router(labels.router)
app.include_router(tasks.router)
app.include_router(comments.router)


@app.get("/health", tags=["System"])
def health_check(db: Annotated[Session, Depends(get_db)]):
    """Проверка соединения с базой данных."""
    try:
        db.execute(text("SELECT 1"))
        logger.info("Проверка состояния системы прошла успешно")
        return {"status": "ok"}
    except SQLAlchemyError:
        logger.exception("Ошибка проверки соединения с базой данных")
        raise HTTPException(
            status_code=500,
            detail="Database connection error",
        )



@app.get("/logging-demo", tags=["System"])
def logging_demo():
    """Демонстрация пяти уровней логирования."""
    logger.debug("DEBUG: Отладочная информация")
    logger.info("INFO: Информационное сообщение")
    logger.warning("WARNING: Предупреждение")
    logger.error("ERROR: Сообщение об ошибке")
    logger.critical("CRITICAL: Критическая ошибка")

    return {"message": "Все пять уровней логирования продемонстрированы"}


@app.get("/", tags=["System"])
def root():
    return {
        "message": "Welcome to TaskFlow API! Check /docs for documentation."
    }

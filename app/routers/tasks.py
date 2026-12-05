from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.logger import logger

router = APIRouter(prefix="/v1/tasks", tags=["Tasks"])


@router.get("", response_model=list[schemas.TaskResponse])
def get_tasks(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int | None, Query()] = None,
    status_filter: Annotated[schemas.TaskStatus | None, Query(alias="status")] = None,
):
    query = db.query(models.Task)
    if project_id is not None:
        query = query.filter(models.Task.project_id == project_id)
    if status_filter is not None:
        query = query.filter(models.Task.status == status_filter)
    return query.all()


@router.get("/{task_id}", response_model=schemas.TaskResponse)
def get_task(task_id: int, db: Annotated[Session, Depends(get_db)]):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        logger.warning("Task not found: id=%s", task_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.post("", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task_in: schemas.TaskCreate, db: Annotated[Session, Depends(get_db)]):
    task = models.Task(**task_in.model_dump())
    db.add(task)
    try:
        db.commit()
        db.refresh(task)
    except IntegrityError:
        db.rollback()
        logger.warning("Failed to create task: invalid foreign key (project, assignee, or label)")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invalid foreign key (project, assignee, or label)",
        )
    except Exception:
        db.rollback()
        logger.exception("Error while creating task")
        raise
    logger.info("Task created successfully: id=%s", task.id)
    return task


@router.patch("/{task_id}", response_model=schemas.TaskResponse)
def update_task(
    task_id: int,
    task_in: schemas.TaskUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        logger.warning("Task not found: id=%s", task_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    update_data = task_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(task, key, value)
    task.updated_at = datetime.now(UTC)

    try:
        db.commit()
        db.refresh(task)
    except IntegrityError:
        db.rollback()
        logger.warning("Failed to update task id=%s: invalid foreign key reference", task_id)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Invalid foreign key reference")
    except Exception:
        db.rollback()
        logger.exception("Error while updating task: id=%s", task_id)
        raise
    logger.info("Task updated successfully: id=%s", task.id)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Annotated[Session, Depends(get_db)]):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        logger.warning("Task not found: id=%s", task_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    try:
        db.delete(task)
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Error while deleting task: id=%s", task_id)
        raise
    logger.info("Task deleted successfully: id=%s", task_id)

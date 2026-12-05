from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.logger import logger

router = APIRouter(prefix="/v1/projects", tags=["Projects"])


@router.get("", response_model=list[schemas.ProjectResponse])
def get_projects(db: Annotated[Session, Depends(get_db)]):
    return db.query(models.Project).all()


@router.get("/{project_id}", response_model=schemas.ProjectResponse)
def get_project(project_id: int, db: Annotated[Session, Depends(get_db)]):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        logger.warning("Project not found: id=%s", project_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.post("", response_model=schemas.ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project_in: schemas.ProjectCreate, db: Annotated[Session, Depends(get_db)]):
    project = models.Project(**project_in.model_dump())
    db.add(project)
    try:
        db.commit()
        db.refresh(project)
    except IntegrityError:
        db.rollback()
        logger.warning("Failed to create project: integrity error")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Project conflict")
    except Exception:
        db.rollback()
        logger.exception("Error while creating project")
        raise
    logger.info("Project created successfully: id=%s", project.id)
    return project


@router.patch("/{project_id}", response_model=schemas.ProjectResponse)
def update_project(
    project_id: int,
    project_in: schemas.ProjectUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        logger.warning("Project not found: id=%s", project_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    update_data = project_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(project, key, value)

    try:
        db.commit()
        db.refresh(project)
    except Exception:
        db.rollback()
        logger.exception("Error while updating project: id=%s", project_id)
        raise
    logger.info("Project updated successfully: id=%s", project.id)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Annotated[Session, Depends(get_db)]):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        logger.warning("Project not found: id=%s", project_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    try:
        db.delete(project)
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Error while deleting project: id=%s", project_id)
        raise
    logger.info("Project deleted successfully: id=%s", project_id)

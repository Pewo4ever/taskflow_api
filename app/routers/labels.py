from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.logger import logger

router = APIRouter(prefix="/v1/labels", tags=["Labels"])


@router.get("", response_model=list[schemas.LabelResponse])
def get_labels(db: Annotated[Session, Depends(get_db)]):
    return db.query(models.Label).all()


@router.get("/{label_id}", response_model=schemas.LabelResponse)
def get_label(label_id: int, db: Annotated[Session, Depends(get_db)]):
    label = db.query(models.Label).filter(models.Label.id == label_id).first()
    if not label:
        logger.warning("Label not found: id=%s", label_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Label not found")
    return label


@router.post("", response_model=schemas.LabelResponse, status_code=status.HTTP_201_CREATED)
def create_label(label_in: schemas.LabelCreate, db: Annotated[Session, Depends(get_db)]):
    label = models.Label(**label_in.model_dump())
    db.add(label)
    try:
        db.commit()
        db.refresh(label)
    except IntegrityError:
        db.rollback()
        logger.warning("Failed to create label: name=%s already exists", label_in.name)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Label with this name already exists",
        )
    except Exception:
        db.rollback()
        logger.exception("Error while creating label")
        raise
    logger.info("Label created successfully: id=%s", label.id)
    return label


@router.patch("/{label_id}", response_model=schemas.LabelResponse)
def update_label(
    label_id: int,
    label_in: schemas.LabelUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    label = db.query(models.Label).filter(models.Label.id == label_id).first()
    if not label:
        logger.warning("Label not found: id=%s", label_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Label not found")

    update_data = label_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(label, key, value)

    try:
        db.commit()
        db.refresh(label)
    except IntegrityError:
        db.rollback()
        logger.warning("Failed to update label id=%s: name conflict", label_id)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Label name conflict")
    except Exception:
        db.rollback()
        logger.exception("Error while updating label: id=%s", label_id)
        raise
    logger.info("Label updated successfully: id=%s", label.id)
    return label


@router.delete("/{label_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_label(label_id: int, db: Annotated[Session, Depends(get_db)]):
    label = db.query(models.Label).filter(models.Label.id == label_id).first()
    if not label:
        logger.warning("Label not found: id=%s", label_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Label not found")
    try:
        db.delete(label)
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Error while deleting label: id=%s", label_id)
        raise
    logger.info("Label deleted successfully: id=%s", label_id)

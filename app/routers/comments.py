from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.logger import logger

router = APIRouter(prefix="/v1/comments", tags=["Comments"])


@router.get("", response_model=list[schemas.CommentResponse])
def get_comments(
    db: Annotated[Session, Depends(get_db)],
    task_id: Annotated[int | None, Query()] = None,
):
    query = db.query(models.Comment)
    if task_id is not None:
        query = query.filter(models.Comment.task_id == task_id)
    return query.all()


@router.get("/{comment_id}", response_model=schemas.CommentResponse)
def get_comment(comment_id: int, db: Annotated[Session, Depends(get_db)]):
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        logger.warning("Comment not found: id=%s", comment_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    return comment


@router.post("", response_model=schemas.CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(comment_in: schemas.CommentCreate, db: Annotated[Session, Depends(get_db)]):
    comment = models.Comment(**comment_in.model_dump())
    db.add(comment)
    try:
        db.commit()
        db.refresh(comment)
    except IntegrityError:
        db.rollback()
        logger.warning("Failed to create comment: invalid task_id or author_id")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Invalid task_id or author_id")
    except Exception:
        db.rollback()
        logger.exception("Error while creating comment")
        raise
    logger.info("Comment created successfully: id=%s", comment.id)
    return comment


@router.patch("/{comment_id}", response_model=schemas.CommentResponse)
def update_comment(
    comment_id: int,
    comment_in: schemas.CommentUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        logger.warning("Comment not found: id=%s", comment_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")

    update_data = comment_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(comment, key, value)

    try:
        db.commit()
        db.refresh(comment)
    except Exception:
        db.rollback()
        logger.exception("Error while updating comment: id=%s", comment_id)
        raise
    logger.info("Comment updated successfully: id=%s", comment.id)
    return comment


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: int, db: Annotated[Session, Depends(get_db)]):
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        logger.warning("Comment not found: id=%s", comment_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    try:
        db.delete(comment)
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Error while deleting comment: id=%s", comment_id)
        raise
    logger.info("Comment deleted successfully: id=%s", comment_id)

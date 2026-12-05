from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.logger import logger

router = APIRouter(prefix="/v1/users", tags=["Users"])


@router.get("", response_model=list[schemas.UserResponse])
def get_users(db: Annotated[Session, Depends(get_db)]):
    return db.query(models.User).all()


@router.get("/{user_id}", response_model=schemas.UserResponse)
def get_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        logger.warning("User not found: id=%s", user_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.post("", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_in: schemas.UserCreate, db: Annotated[Session, Depends(get_db)]):
    user = models.User(**user_in.model_dump())
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        logger.warning("Failed to create user: email %s already exists", user_in.email)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists",
        )
    except Exception:
        db.rollback()
        logger.exception("Error while creating user")
        raise
    logger.info("User created successfully: id=%s", user.id)
    return user


@router.patch("/{user_id}", response_model=schemas.UserResponse)
def update_user(
    user_id: int,
    user_in: schemas.UserUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        logger.warning("User not found: id=%s", user_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    update_data = user_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        logger.warning("Failed to update user id=%s: email conflict", user_id)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email conflict")
    except Exception:
        db.rollback()
        logger.exception("Error while updating user: id=%s", user_id)
        raise
    logger.info("User updated successfully: id=%s", user.id)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        logger.warning("User not found: id=%s", user_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    try:
        db.delete(user)
        db.commit()
    except IntegrityError:
        db.rollback()
        logger.error("Cannot delete user id=%s: existing comments conflict", user_id)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete user with existing comments",
        )
    except Exception:
        db.rollback()
        logger.exception("Error while deleting user: id=%s", user_id)
        raise
    logger.info("User deleted successfully: id=%s", user_id)

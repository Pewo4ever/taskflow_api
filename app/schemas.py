from datetime import datetime
from typing import Annotated, Literal, Optional
from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, field_validator


def strip_and_check_non_empty(value: str) -> str:
    if not value or not value.strip():
        raise ValueError("String must not be empty or whitespace only")
    return value


NonEmptyStr = Annotated[str, AfterValidator(strip_and_check_non_empty)]
PositiveInt = Annotated[int, Field(gt=0)]

UserRole = Literal["operator", "admin"]
TaskStatus = Literal["open", "in_progress", "done"]
TaskPriority = Literal["low", "medium", "high"]
HexColor = Annotated[str, Field(pattern=r"^#[0-9a-fA-F]{6}$")]


# --- USERS ---
class UserBase(BaseModel):
    email: EmailStr
    display_name: Annotated[NonEmptyStr, Field(max_length=255)]
    role: UserRole = "operator"


class UserCreate(UserBase):
    model_config = ConfigDict(extra="forbid")


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: Optional[EmailStr] = None
    display_name: Optional[Annotated[NonEmptyStr, Field(max_length=255)]] = None
    role: Optional[UserRole] = None

    @field_validator("email", "display_name", "role", mode="before")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return value


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


# --- PROJECTS ---
class ProjectBase(BaseModel):
    name: Annotated[NonEmptyStr, Field(max_length=200)]
    description: Optional[str] = None


class ProjectCreate(ProjectBase):
    model_config = ConfigDict(extra="forbid")


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Optional[Annotated[NonEmptyStr, Field(max_length=200)]] = None
    description: Optional[str] = None

    @field_validator("name", mode="before")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return value


class ProjectResponse(ProjectBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


# --- LABELS ---
class LabelBase(BaseModel):
    name: Annotated[NonEmptyStr, Field(max_length=64)]
    color: HexColor = "#6b7280"


class LabelCreate(LabelBase):
    model_config = ConfigDict(extra="forbid")


class LabelUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Optional[Annotated[NonEmptyStr, Field(max_length=64)]] = None
    color: Optional[HexColor] = None

    @field_validator("name", "color", mode="before")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return value


class LabelResponse(LabelBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


# --- TASKS ---
class TaskBase(BaseModel):
    project_id: PositiveInt
    assignee_id: Optional[PositiveInt] = None
    label_id: Optional[PositiveInt] = None
    title: Annotated[NonEmptyStr, Field(max_length=200)]
    description: Optional[str] = None
    status: TaskStatus = "open"
    priority: TaskPriority = "medium"


class TaskCreate(TaskBase):
    model_config = ConfigDict(extra="forbid")


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: Optional[PositiveInt] = None
    assignee_id: Optional[PositiveInt] = None
    label_id: Optional[PositiveInt] = None
    title: Optional[Annotated[NonEmptyStr, Field(max_length=200)]] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None

    @field_validator("project_id", "title", "status", "priority", mode="before")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return value


class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


# --- COMMENTS ---
class CommentBase(BaseModel):
    task_id: PositiveInt
    author_id: PositiveInt
    body: NonEmptyStr


class CommentCreate(CommentBase):
    model_config = ConfigDict(extra="forbid")


class CommentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    task_id: Optional[PositiveInt] = None
    author_id: Optional[PositiveInt] = None
    body: Optional[NonEmptyStr] = None

    @field_validator("task_id", "author_id", "body", mode="before")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return value


class CommentResponse(CommentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime

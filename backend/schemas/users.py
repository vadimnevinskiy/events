from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class EventBrief(BaseModel):
    id: int
    title: str
    description: str | None = None
    guest_limit: int = Field(gt=0, le=10)
    started_at: datetime
    finished_at: datetime
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class User(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr


class UserCreate(User):
    password_hash: str


class UserUpdate(User):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None


class UserResponse(User):
    id: int
    created_at: datetime
    updated_at: datetime

    events_list: list[EventBrief]

    model_config = {"from_attributes": True}

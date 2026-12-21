from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class UserBrief(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class Event(BaseModel):
    title: str
    description: str | None = None
    guest_limit: int = Field(gt=0, le=10)
    started_at: datetime
    finished_at: datetime


class EventCreate(Event):
    pass


class EventUpdate(Event):
    title: str | None = None
    description: str | None = None
    guest_limit: int | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None


class EventResponse(Event):
    id: int
    created_at: datetime
    updated_at: datetime
    author_id: int
    author: UserBrief

    model_config = {"from_attributes": True}

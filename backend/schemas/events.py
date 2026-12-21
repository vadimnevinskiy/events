from pydantic import BaseModel, EmailStr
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
    title: int
    description: str | None = None
    author_id: int
    started_at: datetime
    finished_at: datetime


class EventCreate(Event):
    pass


class EventUpdate(Event):
    title: int | None = None
    description: str | None = None
    author_id: int | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None


class EventResponse(Event):
    id: int
    created_at: datetime
    updated_at: datetime

    author: UserBrief

    model_config = {"from_attributes": True}

from collections.abc import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from models import Event
from repositories import events as crud_events
from repositories import users as crud_users
from schemas import EventCreate, EventUpdate, EventResponse
from errors import EventNotFound, EventCanNotBeDeleted, UserNotFound
from dto import ResponseMessage


async def get_events(db: AsyncSession) -> Sequence[Event]:
    events: Sequence[Event] = await crud_events.get_events(db)
    return events


async def get_event(event_id: int, db: AsyncSession) -> Event:
    event: Event = await crud_events.get_event_by_id(event_id, db)

    if event is None:
        raise EventNotFound(event_id=event_id)

    return event


async def create_event(new_event: EventCreate, user_id: int, db: AsyncSession) -> Event:
    user = await crud_users.get_user_by_id(user_id, db)

    if user is None:
        raise UserNotFound(user_id=user_id)

    event: Event = Event(
        title=new_event.title,
        description=new_event.description,
        author_id=user.id,
        started_at=new_event.started_at,
        finished_at=new_event.finished_at,
    )

    try:
        created_event = await crud_events.create_event(event, db)
        await db.commit()
        event = await crud_events.get_event_by_id(created_event.id, db)
        return event
    except IntegrityError as exc:
        await db.rollback()

        raise


async def delete_event(event_id: int, db: AsyncSession) -> ResponseMessage:
    event: Event = await crud_events.get_event_by_id(event_id, db)

    if event is None:
        raise EventNotFound(event_id=event_id)

    try:
        result: ResponseMessage = await crud_events.delete_event(event, db)
        await db.commit()
        return result
    except IntegrityError as exc:
        await db.rollback()
        raise EventCanNotBeDeleted(event_id)


async def update_event(
    event_id: int, new_event: EventUpdate, db: AsyncSession
) -> Event:
    event: Event = await crud_events.get_event_by_id(event_id, db)

    if event is None:
        raise EventNotFound(event_id=event_id)

    event_data = new_event.model_dump(exclude_unset=True)

    for field, value in event_data.items():
        setattr(event, field, value)

    try:
        updated_event = await crud_events.update_event(event, db)
        await db.commit()
        await db.refresh(updated_event)
        return updated_event
    except IntegrityError as exc:
        await db.rollback()
        raise

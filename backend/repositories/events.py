from collections.abc import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from models import Event
from sqlalchemy import select, asc, desc
from sqlalchemy.orm import selectinload
from dto import ResponseMessage


async def get_events(db: AsyncSession) -> Sequence[Event]:
    sql_query = (
        select(Event)
        .options(selectinload(Event.author))
        .order_by(desc(Event.created_at))
    )
    result = await db.scalars(sql_query)
    events: Sequence[Event] = result.all()

    return events


async def get_event_by_id(event_id: int, db: AsyncSession) -> Event | None:
    sql_query = (
        select(Event).options(selectinload(Event.author)).where(Event.id == event_id)
    )
    result = await db.scalars(sql_query)
    event: Event | None = result.first()

    return event


async def create_event(event: Event, db: AsyncSession) -> Event:
    db.add(event)
    await db.flush()
    await db.refresh(event)

    return event


async def delete_event(event: Event, db: AsyncSession) -> ResponseMessage:
    await db.delete(event)
    await db.flush()

    return ResponseMessage(status_code=200, message=f"Event {event.id} was deleted")


async def update_event(event: Event, db: AsyncSession) -> Event:
    await db.flush()
    await db.refresh(event)

    return event

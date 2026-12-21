from collections.abc import Sequence
from fastapi import APIRouter, Depends, HTTPException, status
from schemas import EventResponse
from models import Event
from sqlalchemy.ext.asyncio import AsyncSession
from db_helper import db_helper
from services import events as service_event

router = APIRouter(prefix="/events", tags=["Events"])


@router.get("/", response_model=list[EventResponse])
async def get_events(
    db: AsyncSession = Depends(db_helper.get_db),
) -> list[EventResponse]:
    events: Sequence[Event] = await service_event.get_events(db)

    return [EventResponse.model_validate(event) for event in events]

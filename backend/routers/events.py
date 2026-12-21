from collections.abc import Sequence
from fastapi import APIRouter, Depends, HTTPException, status
from schemas import EventResponse, EventCreate, EventUpdate
from models import Event
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from db_helper import db_helper
from services import events as service_event
from errors import EventNotFound, EventCanNotBeDeleted, UserNotFound
from dto import ResponseMessage

router = APIRouter(prefix="/events", tags=["Events"])


@router.get("/", response_model=list[EventResponse])
async def get_events(
    db: AsyncSession = Depends(db_helper.get_db),
) -> list[EventResponse]:
    events: Sequence[Event] = await service_event.get_events(db)

    return [EventResponse.model_validate(event) for event in events]


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: int, db: AsyncSession = Depends(db_helper.get_db)
) -> EventResponse:
    try:
        event = await service_event.get_event(event_id, db)
        return EventResponse.model_validate(event)
    except EventNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/", response_model=EventResponse)
async def create_event(
    new_event: EventCreate, user_id: int, db: AsyncSession = Depends(db_helper.get_db)
) -> EventResponse:
    try:
        event: Event = await service_event.create_event(new_event, user_id, db)
        return EventResponse.model_validate(event)
    except UserNotFound as exc_user_not_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc_user_not_found)
        )
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete("/{event_id}", response_model=ResponseMessage)
async def delete_event(
    event_id: int, db: AsyncSession = Depends(db_helper.get_db)
) -> ResponseMessage:
    try:
        result: ResponseMessage = await service_event.delete_event(event_id, db)
        return ResponseMessage.model_validate(result)
    except EventNotFound as exc_not_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc_not_found)
        )
    except EventCanNotBeDeleted as exc_can_not_be_deleted:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc_can_not_be_deleted)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(f"Error = {e}")
        )


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: int,
    new_event: EventUpdate,
    db: AsyncSession = Depends(db_helper.get_db),
) -> EventResponse:
    try:
        user = await service_event.update_event(event_id, new_event, db)
        return EventResponse.model_validate(user)
    except EventNotFound as exc_not_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc_not_found)
        )
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

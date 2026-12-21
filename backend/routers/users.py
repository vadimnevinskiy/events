from collections.abc import Sequence
from fastapi import APIRouter, Depends, HTTPException, status
from models import User
from schemas import UserResponse, UserCreate, UserUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from db_helper import db_helper
from services import users as service_user
from errors import UserNotFound, UserAlreadyExists, UserCanNotBeDeleted
from dto import ResponseMessage

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=list[UserResponse])
async def get_users(db: AsyncSession = Depends(db_helper.get_db)) -> list[UserResponse]:
    users: Sequence[User] = await service_user.get_users(db)

    return [UserResponse.model_validate(user) for user in users]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int, db: AsyncSession = Depends(db_helper.get_db)
) -> UserResponse:
    try:
        user: User = await service_user.get_user(user_id, db)
        return UserResponse.model_validate(user)
    except UserNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/", response_model=UserResponse)
async def create_user(
    new_user: UserCreate, db: AsyncSession = Depends(db_helper.get_db)
) -> UserResponse:
    try:
        user: User = await service_user.create_user(new_user, db)
        return UserResponse.model_validate(user)
    except UserAlreadyExists as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete("/{user_id}", response_model=ResponseMessage)
async def delete_user(
    user_id: int, db: AsyncSession = Depends(db_helper.get_db)
) -> ResponseMessage:
    try:
        result: ResponseMessage = await service_user.delete_user(user_id, db)
        return ResponseMessage.model_validate(result)
    except UserNotFound as exc_not_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc_not_found)
        )
    except UserCanNotBeDeleted as exc_can_not_be_deleted:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc_can_not_be_deleted)
        )
    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(f"Error = {e}")
        )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int, new_user: UserUpdate, db: AsyncSession = Depends(db_helper.get_db)
) -> UserResponse:
    try:
        user = await service_user.update_user(user_id, new_user, db)
        return UserResponse.model_validate(user)
    except UserNotFound as exc_not_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc_not_found)
        )
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

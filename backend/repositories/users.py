from collections.abc import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, asc
from sqlalchemy.orm import selectinload
from models import User
from dto import ResponseMessage


async def get_users(db: AsyncSession) -> Sequence[User]:
    sql_query = (
        select(User)
        .order_by(asc(User.created_at))
        .options(selectinload(User.events_list))
    )
    result = await db.scalars(sql_query)

    users: Sequence[User] = result.all()

    return users


async def get_user_by_id(user_id: int, db: AsyncSession) -> User | None:
    sql_query = (
        select(User).options(selectinload(User.events_list)).where(User.id == user_id)
    )
    result = await db.scalars(sql_query)

    user: User | None = result.first()

    return user


async def get_user_by_email(email: str, db: AsyncSession) -> User | None:
    sql_query = (
        select(User).options(selectinload(User.events_list)).where(User.email == email)
    )
    result = await db.scalars(sql_query)

    user: User | None = result.first()

    return user


async def create_user(user: User, db: AsyncSession) -> User:
    db.add(user)
    await db.flush()
    await db.refresh(user)

    return user


async def delete_user(user: User, db: AsyncSession) -> ResponseMessage:
    await db.delete(user)
    await db.flush()

    return ResponseMessage(status_code=200, message=f"User {user.id} was deleted")


async def update_user(user: User, db: AsyncSession) -> User:
    await db.flush()
    await db.refresh(user)

    return user

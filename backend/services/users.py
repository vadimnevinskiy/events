from collections.abc import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from models import User
from repositories import users as crud_users
from errors import UserNotFound, UserAlreadyExists, UserCanNotBeDeleted
from schemas import UserCreate, UserUpdate
from dto import ResponseMessage


async def get_users(db: AsyncSession) -> Sequence[User]:
    users: Sequence[User] = await crud_users.get_users(db)

    return users


async def get_user(user_id: int, db: AsyncSession) -> User:
    user: User | None = await crud_users.get_user_by_id(user_id, db)

    if user is None:
        raise UserNotFound(user_id=user_id)

    return user


async def create_user(new_user: UserCreate, db: AsyncSession) -> User:
    exists_email: User | None = await crud_users.get_user_by_email(new_user.email, db)

    if exists_email is not None:
        raise UserAlreadyExists(email=new_user.email)

    user: User = User(
        first_name=new_user.first_name,
        last_name=new_user.last_name,
        email=new_user.email,
        password_hash=new_user.password_hash,
    )

    try:
        created_user: User = await crud_users.create_user(user, db)
        await db.commit()
        user: User = await crud_users.get_user_by_id(created_user.id, db)
        return user
    except IntegrityError as exc:
        await db.rollback()

        constraint = getattr(exc.orig, "constraint_name", None)

        if constraint == "user_email_key":
            raise UserAlreadyExists(email=new_user.email) from exc

        raise


async def delete_user(user_id: int, db: AsyncSession) -> ResponseMessage:
    user = await crud_users.get_user_by_id(user_id, db)

    if user is None:
        raise UserNotFound(user_id)

    try:
        response: ResponseMessage = await crud_users.delete_user(user, db)
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise UserCanNotBeDeleted(user_id) from exc

    return response


async def update_user(user_id: int, new_user: UserUpdate, db: AsyncSession) -> User:
    user = await crud_users.get_user_by_id(user_id, db)

    if user is None:
        raise UserNotFound(user_id)

    exists_email: User | None = await crud_users.get_user_by_email(new_user.email, db)

    if exists_email is not None:
        raise UserAlreadyExists(email=new_user.email)

    new_user_data = new_user.model_dump(exclude_unset=True)

    for field, value in new_user_data.items():
        setattr(user, field, value)

    try:
        updated_user: User = await crud_users.update_user(user, db)
        await db.commit()
        return updated_user
    except IntegrityError as exc:
        await db.rollback()

        constraint = getattr(exc.orig, "constraint_name", None)

        if constraint == "user_email_key":
            raise UserAlreadyExists(email=new_user.email) from exc

        raise

from .users import (
    get_users,
    get_user_by_id,
    get_user_by_email,
    create_user,
    update_user,
    delete_user,
)

from .events import (
    get_events,
    get_event_by_id,
    create_event,
    update_event,
    delete_event,
)

users_all = [
    "get_users",
    "get_user_by_id",
    "get_user_by_email",
    "create_user",
    "update_user",
    "delete_user",
]

events_all = [
    "get_events",
    "get_event_by_id",
    "create_event",
    "update_event",
    "delete_event",
]

__all__ = [*users_all, *events_all]

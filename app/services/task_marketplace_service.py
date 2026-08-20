from datetime import datetime, time
from zoneinfo import ZoneInfo


NIGERIA_TIMEZONE = ZoneInfo(
    "Africa/Lagos"
)


TASKS_OPEN_TIME = time(
    9,
    0,
)


TASKS_CLOSE_TIME = time(
    18,
    0,
)


def get_nigeria_now() -> datetime:
    """
    Return the current time in Nigeria.
    """

    return datetime.now(
        NIGERIA_TIMEZONE
    )


def are_tasks_open() -> bool:
    """
    Determine whether the global task marketplace
    is currently open.
    """

    now = get_nigeria_now()

    current_time = now.time()

    return (
        TASKS_OPEN_TIME
        <= current_time
        < TASKS_CLOSE_TIME
    )


def get_task_marketplace_status() -> dict:
    """
    Return marketplace availability information
    for the frontend.
    """

    now = get_nigeria_now()

    is_open = are_tasks_open()

    return {
        "is_open": is_open,
        "timezone": "Africa/Lagos",
        "opens_at": "09:00",
        "closes_at": "18:00",
        "current_time": now.strftime(
            "%H:%M:%S"
        ),
    }
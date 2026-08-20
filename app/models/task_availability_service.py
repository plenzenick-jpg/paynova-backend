from datetime import datetime, time
from zoneinfo import ZoneInfo

from fastapi import HTTPException

from app.models.task import Task


NIGERIA_TIMEZONE = ZoneInfo("Africa/Lagos")

TASKS_OPEN_TIME = time(9, 0)
TASKS_CLOSE_TIME = time(18, 0)


# ============================================================
# CURRENT NIGERIA TIME
# ============================================================

def get_nigeria_now() -> datetime:
    """
    Return the current date/time in Nigeria.
    """

    return datetime.now(NIGERIA_TIMEZONE)


# ============================================================
# CHECK TASK MARKETPLACE HOURS
# ============================================================

def is_task_marketplace_open() -> bool:
    """
    Tasks are available to users from 9:00 AM
    until 6:00 PM Nigeria time.
    """

    now = get_nigeria_now()
    current_time = now.time()

    return (
        TASKS_OPEN_TIME
        <= current_time
        < TASKS_CLOSE_TIME
    )


# ============================================================
# MARKETPLACE STATUS
# ============================================================

def get_task_marketplace_status() -> dict:
    """
    Return the current task marketplace status.
    """

    now = get_nigeria_now()

    is_open = (
        TASKS_OPEN_TIME
        <= now.time()
        < TASKS_CLOSE_TIME
    )

    return {
        "is_open": is_open,
        "opens_at": TASKS_OPEN_TIME.strftime("%H:%M"),
        "closes_at": TASKS_CLOSE_TIME.strftime("%H:%M"),
        "timezone": "Africa/Lagos",
        "current_time": now.strftime("%H:%M:%S"),
    }


# ============================================================
# CHECK INDIVIDUAL TASK
# ============================================================

def is_task_available(task: Task) -> bool:
    """
    Determine whether a task can currently be claimed.

    The task must:
    - Be active
    - Be inside the 9 AM - 6 PM marketplace window
    """

    if not task.is_active:
        return False

    return is_task_marketplace_open()


# ============================================================
# REQUIRE MARKETPLACE OPEN
# ============================================================

def require_task_marketplace_open():
    """
    Raise an error when a user attempts to access/claim
    tasks outside the daily marketplace window.
    """

    if is_task_marketplace_open():
        return

    raise HTTPException(
        status_code=403,
        detail={
            "code": "TASK_MARKETPLACE_CLOSED",
            "message": (
                "Tasks are currently closed. "
                "Task access opens daily at 9:00 AM "
                "and closes at 6:00 PM Nigeria time."
            ),
            "opens_at": "09:00",
            "closes_at": "18:00",
            "timezone": "Africa/Lagos",
        },
    )
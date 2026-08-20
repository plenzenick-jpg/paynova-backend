from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.task import Task
from app.models.task_claim import TaskClaim

from app.services.task_access_service import has_task_access


NIGERIA_TIMEZONE = ZoneInfo("Africa/Lagos")


# ============================================================
# TASK MARKETPLACE SCHEDULE
# ============================================================

TASKS_OPEN_TIME = time(9, 0)
TASKS_CLOSE_TIME = time(18, 0)

MAX_DAILY_TASKS = 3


# ============================================================
# TASK MARKETPLACE STATUS
# ============================================================

def get_task_marketplace_status():
    """
    Returns whether the Task Marketplace is currently open.

    Schedule:
        09:00 AM -> OPEN
        06:00 PM -> CLOSED

    All times are Nigeria time.
    """

    now = datetime.now(
        NIGERIA_TIMEZONE
    )

    current_time = now.time()

    is_open = (
        TASKS_OPEN_TIME
        <= current_time
        < TASKS_CLOSE_TIME
    )

    return {
        "is_open": is_open,
        "opens_at": "09:00",
        "closes_at": "18:00",
        "timezone": "Africa/Lagos",
        "current_time": now.strftime("%H:%M:%S"),
    }


# ============================================================
# CHECK MARKETPLACE OPEN
# ============================================================

def require_task_marketplace_open():
    """
    Prevent users from accessing/claiming tasks outside
    the 9 AM - 6 PM Nigeria task window.
    """

    status = get_task_marketplace_status()

    if not status["is_open"]:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "TASK_MARKETPLACE_CLOSED",
                "message": (
                    "Tasks are currently closed. "
                    "Tasks are available from 9:00 AM "
                    "to 6:00 PM daily."
                ),
                "opens_at": status["opens_at"],
                "closes_at": status["closes_at"],
                "timezone": status["timezone"],
            },
        )


# ============================================================
# NIGERIA DAY RANGE
# ============================================================

def get_nigeria_day_range():
    """
    Returns the start and end of the current Nigerian day
    as naive UTC datetimes.

    Database timestamps are stored using UTC.
    """

    nigeria_now = datetime.now(
        NIGERIA_TIMEZONE
    )

    nigeria_today = nigeria_now.date()

    start_of_day_nigeria = datetime(
        nigeria_today.year,
        nigeria_today.month,
        nigeria_today.day,
        0,
        0,
        0,
        tzinfo=NIGERIA_TIMEZONE,
    )

    start_of_next_day_nigeria = (
        start_of_day_nigeria
        .replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        )
    )

    from datetime import timedelta

    start_of_next_day_nigeria += timedelta(
        days=1
    )

    start_utc = (
        start_of_day_nigeria
        .astimezone(ZoneInfo("UTC"))
        .replace(tzinfo=None)
    )

    end_utc = (
        start_of_next_day_nigeria
        .astimezone(ZoneInfo("UTC"))
        .replace(tzinfo=None)
    )

    return start_utc, end_utc


# ============================================================
# DAILY COMPLETED TASK COUNT
# ============================================================

def get_daily_task_count(
    db: Session,
    user_id: int,
) -> int:

    start_utc, end_utc = get_nigeria_day_range()

    count = db.scalar(
        select(func.count(TaskClaim.id))
        .where(
            TaskClaim.user_id == user_id,
            TaskClaim.status == "APPROVED",
            TaskClaim.reward_paid.is_(True),
            TaskClaim.completed_at >= start_utc,
            TaskClaim.completed_at < end_utc,
        )
    )

    return count or 0


# ============================================================
# GET AVAILABLE TASKS
# ============================================================

def get_available_tasks(
    db: Session,
    user_id: int,
):
    """
    Return tasks available to a user.

    Requirements:

    1. User must have active Task Access.
    2. Marketplace must currently be open.
    3. Task must be active.
    4. Task must not have reached its completion limit.
    5. User must not have already completed the task.
    6. User must not already have an active claim.
    """

    # --------------------------------------------------------
    # TASK ACCESS
    # --------------------------------------------------------

    if not has_task_access(
        db=db,
        user_id=user_id,
    ):
        raise HTTPException(
            status_code=403,
            detail={
                "code": "TASK_ACCESS_REQUIRED",
                "message": (
                    "You need an active Task Access "
                    "plan to access tasks."
                ),
            },
        )

    # --------------------------------------------------------
    # MARKETPLACE SCHEDULE
    # --------------------------------------------------------

    require_task_marketplace_open()

    # --------------------------------------------------------
    # GET ACTIVE TASKS
    # --------------------------------------------------------

    statement = (
        select(Task)
        .where(
            Task.is_active.is_(True)
        )
        .order_by(
            Task.created_at.desc()
        )
    )

    tasks = db.scalars(
        statement
    ).all()

    available_tasks = []

    for task in tasks:

        # ----------------------------------------------------
        # GLOBAL COMPLETION LIMIT
        # ----------------------------------------------------

        if (
            task.max_completions is not None
            and task.completion_count
            >= task.max_completions
        ):
            continue

        # ----------------------------------------------------
        # USER COMPLETION RULE
        # ----------------------------------------------------

        # Users cannot complete the same task more than once.
        #
        # allow_repeat is deliberately ignored here because
        # PayNova currently uses one claim per task per user.

        completed_claim = db.scalar(
            select(TaskClaim).where(
                TaskClaim.task_id == task.id,
                TaskClaim.user_id == user_id,
                TaskClaim.status == "APPROVED",
                TaskClaim.reward_paid.is_(True),
            )
        )

        if completed_claim:
            continue

        # ----------------------------------------------------
        # ACTIVE CLAIM
        # ----------------------------------------------------

        active_claim = db.scalar(
            select(TaskClaim).where(
                TaskClaim.task_id == task.id,
                TaskClaim.user_id == user_id,
                TaskClaim.status.in_(
                    [
                        "CLAIMED",
                        "SUBMITTED",
                    ]
                ),
            )
        )

        if active_claim:
            continue

        available_tasks.append(task)

    return available_tasks


# ============================================================
# GET SINGLE TASK
# ============================================================

def get_task(
    db: Session,
    user_id: int,
    task_id: int,
):
    """
    Get one task only if the user is eligible to access it.
    """

    # --------------------------------------------------------
    # TASK ACCESS
    # --------------------------------------------------------

    if not has_task_access(
        db=db,
        user_id=user_id,
    ):
        raise HTTPException(
            status_code=403,
            detail={
                "code": "TASK_ACCESS_REQUIRED",
                "message": (
                    "You need an active Task Access "
                    "plan to access tasks."
                ),
            },
        )

    # --------------------------------------------------------
    # MARKETPLACE
    # --------------------------------------------------------

    require_task_marketplace_open()

    # --------------------------------------------------------
    # FIND TASK
    # --------------------------------------------------------

    task = db.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.is_active.is_(True),
        )
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    # --------------------------------------------------------
    # COMPLETION LIMIT
    # --------------------------------------------------------

    if (
        task.max_completions is not None
        and task.completion_count
        >= task.max_completions
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "This task has reached its "
                "maximum number of completions."
            ),
        )

    # --------------------------------------------------------
    # PREVENT REPEAT
    # --------------------------------------------------------

    completed_claim = db.scalar(
        select(TaskClaim).where(
            TaskClaim.task_id == task.id,
            TaskClaim.user_id == user_id,
            TaskClaim.status == "APPROVED",
            TaskClaim.reward_paid.is_(True),
        )
    )

    if completed_claim:
        raise HTTPException(
            status_code=409,
            detail=(
                "You have already completed this task."
            ),
        )

    return task


# ============================================================
# CLAIM TASK
# ============================================================

def claim_task(
    db: Session,
    user_id: int,
    task_id: int,
):
    # =========================================================
    # TASK ACCESS
    # =========================================================

    if not has_task_access(
        db=db,
        user_id=user_id,
    ):
        raise HTTPException(
            status_code=403,
            detail={
                "code": "TASK_ACCESS_REQUIRED",
                "message": (
                    "You need an active Task Access "
                    "plan to claim tasks."
                ),
            },
        )

    # =========================================================
    # MARKETPLACE HOURS
    # =========================================================

    require_task_marketplace_open()

    # =========================================================
    # DAILY LIMIT
    # =========================================================

    daily_count = get_daily_task_count(
        db=db,
        user_id=user_id,
    )

    if daily_count >= MAX_DAILY_TASKS:
        raise HTTPException(
            status_code=429,
            detail={
                "code": "DAILY_TASK_LIMIT",
                "message": (
                    "You have completed your maximum "
                    "of 3 tasks for today."
                ),
                "daily_limit": MAX_DAILY_TASKS,
                "completed_today": daily_count,
            },
        )

    # =========================================================
    # FIND AND LOCK TASK
    # =========================================================

    task = db.scalar(
        select(Task)
        .where(
            Task.id == task_id,
            Task.is_active.is_(True),
        )
        .with_for_update()
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found or inactive.",
        )

    # =========================================================
    # GLOBAL COMPLETION LIMIT
    # =========================================================

    if (
        task.max_completions is not None
        and task.completion_count
        >= task.max_completions
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "This task has reached its "
                "maximum number of completions."
            ),
        )

    # =========================================================
    # CHECK EXISTING CLAIM
    # =========================================================

    existing_claim = db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.task_id == task.id,
            TaskClaim.user_id == user_id,
        )
    )

    if existing_claim:
        status_messages = {
            "CLAIMED": (
                "You have already claimed this task."
            ),
            "SUBMITTED": (
                "You have already submitted proof "
                "for this task."
            ),
            "APPROVED": (
                "You have already completed this task."
            ),
            "REJECTED": (
                "This task has already been reviewed "
                "and rejected."
            ),
            "EXPIRED": (
                "Your previous claim for this task "
                "has expired."
            ),
        }

        raise HTTPException(
            status_code=409,
            detail={
                "code": "TASK_ALREADY_CLAIMED",
                "message": status_messages.get(
                    existing_claim.status,
                    "You have already claimed this task.",
                ),
            },
        )

    # =========================================================
    # CREATE CLAIM
    # =========================================================

    now = datetime.utcnow()

    claim = TaskClaim(
        user_id=user_id,
        task_id=task.id,
        status="CLAIMED",
        reward=task.reward,
        reward_paid=False,
        claimed_at=now,
        expires_at=(
            now
            + timedelta(
                minutes=task.claim_duration_minutes
            )
        ),
    )

    db.add(claim)

    # =========================================================
    # COMMIT
    # =========================================================

    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail={
                "code": "TASK_ALREADY_CLAIMED",
                "message": (
                    "You have already claimed this task."
                ),
            },
        )

    db.refresh(claim)

    return claim
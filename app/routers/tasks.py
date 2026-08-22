from datetime import datetime, time
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.task import (
    TaskClaimResponse,
    TaskMarketplaceResponse,
    TaskResponse,
)

from app.schemas.task_history import (
    TaskHistoryResponse,
)

from app.services.task_service import (
    MAX_DAILY_TASKS,
    get_available_tasks,
    get_daily_task_count,
    get_task,
    claim_task,
)

from app.services.task_access_service import (
    get_active_access,
    get_active_plans,
    has_task_access,
)

from app.services.task_history_service import (
    get_task_history,
)


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
)


NIGERIA_TIMEZONE = ZoneInfo("Africa/Lagos")

TASKS_OPEN_TIME = time(9, 0)
TASKS_CLOSE_TIME = time(18, 0)


# ============================================================
# TASK MARKETPLACE
# ============================================================

@router.get(
    "/",
    response_model=TaskMarketplaceResponse,
)
def task_marketplace(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Return the complete Task Marketplace.

    Users without Task Access:
        - Can see available access plans.
        - Receive an empty task list.
        - Do not receive a 403 simply for viewing
          the marketplace.

    Users with Task Access:
        - Can see their active plan.
        - Can see available tasks when the marketplace
          is open.
    """

    # ========================================================
    # CURRENT NIGERIA TIME
    # ========================================================

    now = datetime.now(
        NIGERIA_TIMEZONE
    )

    is_open = (
        TASKS_OPEN_TIME
        <= now.time()
        < TASKS_CLOSE_TIME
    )

    # ========================================================
    # GET ACTIVE ACCESS PLANS
    # ========================================================

    plans = get_active_plans(
        db=db,
    )

    # ========================================================
    # GET USER'S ACTIVE ACCESS
    # ========================================================

    active_access = get_active_access(
        db=db,
        user_id=current_user.id,
    )

    user_has_access = active_access is not None

    # ========================================================
    # GET AVAILABLE TASKS
    # ========================================================

    tasks = []

    completed_today = 0

    if user_has_access and is_open:
        tasks = get_available_tasks(
            db=db,
            user_id=current_user.id,
        )

        completed_today = get_daily_task_count(
            db=db,
            user_id=current_user.id,
        )

    elif user_has_access:
        # Even when the marketplace is closed, return the
        # user's completed count so the frontend has a
        # consistent response.
        completed_today = get_daily_task_count(
            db=db,
            user_id=current_user.id,
        )

    # ========================================================
    # RESPONSE
    # ========================================================

    return {
        "is_open": is_open,

        "opens_at": "09:00",
        "closes_at": "18:00",
        "timezone": "Africa/Lagos",
        "current_time": now.strftime("%H:%M:%S"),

        "completed_today": completed_today,
        "daily_limit": MAX_DAILY_TASKS,

        # ----------------------------------------------------
        # TASK ACCESS
        # ----------------------------------------------------

        "has_task_access": user_has_access,

        "active_plan": (
            active_access.plan
            if active_access and hasattr(
                active_access,
                "plan",
            )
            else None
        ),

        # ----------------------------------------------------
        # AVAILABLE ACCESS PLANS
        # ----------------------------------------------------

        "plans": plans,

        # ----------------------------------------------------
        # AVAILABLE TASKS
        # ----------------------------------------------------

        "tasks": tasks,
    }


# ============================================================
# TASK HISTORY
# ============================================================

@router.get(
    "/history",
    response_model=TaskHistoryResponse,
)
def task_history(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_db
    ),
):
    items = get_task_history(
        db=db,
        user_id=current_user.id,
    )

    return {
        "items": items,
        "total": len(items),
    }


# ============================================================
# GET SINGLE TASK
# ============================================================

@router.get(
    "/{task_id}",
    response_model=TaskResponse,
)
def task_details(
    task_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_db
    ),
):
    # --------------------------------------------------------
    # TASK ACCESS
    # --------------------------------------------------------

    if not has_task_access(
        db=db,
        user_id=current_user.id,
    ):
        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail={
                "code": "TASK_ACCESS_REQUIRED",
                "message": (
                    "Activate a task access plan "
                    "to access tasks."
                ),
            },
        )

    # --------------------------------------------------------
    # TASK
    # --------------------------------------------------------

    return get_task(
        db=db,
        user_id=current_user.id,
        task_id=task_id,
    )


# ============================================================
# CLAIM TASK
# ============================================================

@router.post(
    "/{task_id}/claim",
    response_model=TaskClaimResponse,
)
def claim(
    task_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_db
    ),
):
    # --------------------------------------------------------
    # TASK ACCESS
    # --------------------------------------------------------

    if not has_task_access(
        db=db,
        user_id=current_user.id,
    ):
        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail={
                "code": "TASK_ACCESS_REQUIRED",
                "message": (
                    "Activate a task access plan "
                    "before claiming tasks."
                ),
            },
        )

    # --------------------------------------------------------
    # CLAIM
    # --------------------------------------------------------

    return claim_task(
        db=db,
        user_id=current_user.id,
        task_id=task_id,
    )
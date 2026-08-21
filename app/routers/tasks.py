from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.task import (
    TaskClaimResponse,
    TaskMarketplaceResponse,
    TaskResponse,
)

from app.services.task_service import (
    get_available_tasks,
    get_task,
    claim_task,
)

from app.services.task_access_service import (
    has_task_access,
)
from app.schemas.task_history import (
    TaskHistoryResponse,
)

from app.services.task_history_service import (
    get_task_history,
)

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
)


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
    # --------------------------------------------------------
    # TASK ACCESS
    # --------------------------------------------------------

    if not has_task_access(
        db=db,
        user_id=current_user.id,
    ):
        raise HTTPException(
            status_code=403,
            detail={
                "code": "TASK_ACCESS_REQUIRED",
                "message": (
                    "Activate a task access plan "
                    "to access available tasks."
                ),
            },
        )

    # --------------------------------------------------------
    # MARKETPLACE HOURS
    # --------------------------------------------------------

    from datetime import datetime, time
    from zoneinfo import ZoneInfo

    nigeria_timezone = ZoneInfo(
        "Africa/Lagos"
    )

    now = datetime.now(
        nigeria_timezone
    )

    opens_at = time(
        9,
        0,
    )

    closes_at = time(
        18,
        0,
    )

    is_open = (
        opens_at
        <= now.time()
        < closes_at
    )

    # --------------------------------------------------------
    # OUTSIDE TASK HOURS
    # --------------------------------------------------------

    if not is_open:
        return {
            "is_open": False,
            "opens_at": "09:00",
            "closes_at": "18:00",
            "timezone": "Africa/Lagos",
            "current_time": now.strftime(
                "%H:%M:%S"
            ),
            "completed_today": 0,
            "daily_limit": 3,
            "tasks": [],
        }

    # --------------------------------------------------------
    # GET AVAILABLE TASKS
    # --------------------------------------------------------

    tasks = get_available_tasks(
        db=db,
        user_id=current_user.id,
    )

    # --------------------------------------------------------
    # DAILY COUNT
    # --------------------------------------------------------

    from app.services.task_service import (
        get_daily_task_count,
        MAX_DAILY_TASKS,
    )

    completed_today = get_daily_task_count(
        db=db,
        user_id=current_user.id,
    )

    return {
        "is_open": True,
        "opens_at": "09:00",
        "closes_at": "18:00",
        "timezone": "Africa/Lagos",
        "current_time": now.strftime(
            "%H:%M:%S"
        ),
        "completed_today": completed_today,
        "daily_limit": MAX_DAILY_TASKS,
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
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # --------------------------------------------------------
    # TASK ACCESS
    # --------------------------------------------------------

    if not has_task_access(
        db=db,
        user_id=current_user.id,
    ):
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
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # --------------------------------------------------------
    # TASK ACCESS
    # --------------------------------------------------------

    if not has_task_access(
        db=db,
        user_id=current_user.id,
    ):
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


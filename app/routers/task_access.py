from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.task_access import (
    TaskAccessPlanResponse,
    TaskAccessPurchaseRequest,
    TaskAccessPurchaseResponse,
    UserTaskAccessResponse,
)

from app.services.task_access_service import (
    get_active_plans,
    get_user_access,
    purchase_access_plan,
)


router = APIRouter(
    prefix="/task-access",
    tags=["Task Access"],
)


# ============================================================
# GET AVAILABLE PLANS
# ============================================================

@router.get(
    "/plans",
    response_model=list[TaskAccessPlanResponse],
)
def available_plans(
    db: Session = Depends(get_db),
):
    return get_active_plans(db=db)


# ============================================================
# GET MY ACCESS
# ============================================================

@router.get(
    "/me",
    response_model=UserTaskAccessResponse,
)
def my_task_access(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = get_user_access(
        db=db,
        user_id=current_user.id,
    )

    if not access:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "NO_ACTIVE_TASK_ACCESS",
                "message": (
                    "You do not have an active "
                    "task access plan."
                ),
            },
        )

    return access


# ============================================================
# PURCHASE PLAN
# ============================================================

@router.post(
    "/purchase",
    response_model=TaskAccessPurchaseResponse,
)
def purchase(
    data: TaskAccessPurchaseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        access = purchase_access_plan(
            db=db,
            user_id=current_user.id,
            plan_id=data.plan_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "TASK_ACCESS_PURCHASE_FAILED",
                "message": str(exc),
            },
        )

    return {
        "message": "Task access activated successfully.",
        "access": access,
    }
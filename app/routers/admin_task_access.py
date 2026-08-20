from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.task_access_plan import (
    TaskAccessPlanAdminResponse,
    TaskAccessPlanCreate,
    TaskAccessPlanUpdate,
)

from app.services.admin_task_access_service import (
    create_task_access_plan,
    get_all_task_access_plans,
    get_task_access_plan,
    set_task_access_plan_status,
    update_task_access_plan,
)


router = APIRouter(
    prefix="/admin/task-access",
    tags=["Admin - Task Access"],
)


# ============================================================
# ADMIN AUTHORIZATION
# ============================================================

def require_admin(
    current_user: User = Depends(get_current_user),
):
    from fastapi import HTTPException

    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=403,
            detail="Administrator access required.",
        )

    return current_user


# ============================================================
# GET ALL PLANS
# ============================================================

@router.get(
    "/plans",
    response_model=list[TaskAccessPlanAdminResponse],
)
def get_plans(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return get_all_task_access_plans(
        db=db,
    )


# ============================================================
# GET SINGLE PLAN
# ============================================================

@router.get(
    "/plans/{plan_id}",
    response_model=TaskAccessPlanAdminResponse,
)
def get_plan(
    plan_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return get_task_access_plan(
        db=db,
        plan_id=plan_id,
    )


# ============================================================
# CREATE PLAN
# ============================================================

@router.post(
    "/plans",
    response_model=TaskAccessPlanAdminResponse,
)
def create_plan(
    data: TaskAccessPlanCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return create_task_access_plan(
        db=db,
        data=data,
    )


# ============================================================
# UPDATE PLAN
# ============================================================

@router.patch(
    "/plans/{plan_id}",
    response_model=TaskAccessPlanAdminResponse,
)
def update_plan(
    plan_id: int,
    data: TaskAccessPlanUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return update_task_access_plan(
        db=db,
        plan_id=plan_id,
        data=data,
    )


# ============================================================
# ACTIVATE / DEACTIVATE
# ============================================================

@router.patch(
    "/plans/{plan_id}/status",
    response_model=TaskAccessPlanAdminResponse,
)
def change_plan_status(
    plan_id: int,
    is_active: bool,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return set_task_access_plan_status(
        db=db,
        plan_id=plan_id,
        is_active=is_active,
    )
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.admin_investment import (
    AdminInvestmentPlanResponse,
    AdminInvestmentResponse,
)

from app.services.admin_investment_service import (
    get_investment_plans,
    get_investment_plan,
    activate_investment_plan,
    deactivate_investment_plan,
    get_admin_investments,
    get_admin_investment,
)


router = APIRouter(
    prefix="/admin/investments",
    tags=["Admin Investments"],
)


# ============================================================
# INVESTMENT PLANS
# ============================================================

@router.get(
    "/plans",
    response_model=list[
        AdminInvestmentPlanResponse
    ],
)
def investment_plans(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_investment_plans(
        db=db,
    )


# ============================================================
# SINGLE PLAN
# ============================================================

@router.get(
    "/plans/{plan_id}",
    response_model=AdminInvestmentPlanResponse,
)
def investment_plan(
    plan_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_investment_plan(
        db=db,
        plan_id=plan_id,
    )


# ============================================================
# ACTIVATE PLAN
# ============================================================

@router.post(
    "/plans/{plan_id}/activate",
    response_model=AdminInvestmentPlanResponse,
)
def activate_plan(
    plan_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return activate_investment_plan(
        db=db,
        plan_id=plan_id,
    )


# ============================================================
# DEACTIVATE PLAN
# ============================================================

@router.post(
    "/plans/{plan_id}/deactivate",
    response_model=AdminInvestmentPlanResponse,
)
def deactivate_plan(
    plan_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return deactivate_investment_plan(
        db=db,
        plan_id=plan_id,
    )


# ============================================================
# ALL USER INVESTMENTS
# ============================================================

@router.get(
    "",
    response_model=list[AdminInvestmentResponse],
)
def investments(
    user_id: int | None = None,
    plan_id: int | None = None,
    status: str | None = None,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_investments(
        db=db,
        user_id=user_id,
        plan_id=plan_id,
        status=status,
    )


# ============================================================
# SINGLE INVESTMENT
# ============================================================

@router.get(
    "/{investment_id}",
    response_model=AdminInvestmentResponse,
)
def investment_details(
    investment_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_investment(
        db=db,
        investment_id=investment_id,
    )
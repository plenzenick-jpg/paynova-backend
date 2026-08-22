from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_admin

from app.models.user import User

from app.schemas.admin_investment import (
    AdminInvestmentPlanCreateRequest,
    AdminInvestmentPlanResponse,
    AdminInvestmentPlanStatusRequest,
    AdminInvestmentPlanUpdateRequest,
)

from app.services.admin_investment_service import (
    create_investment_plan,
    get_all_investment_plans,
    get_investment_plan,
    set_investment_plan_status,
    update_investment_plan,
)


router = APIRouter(
    prefix="/admin/investments",
    tags=["Admin Investments"],
)


# ============================================================
# GET ALL INVESTMENT PLANS
# ============================================================


@router.get(
    "/plans",
    response_model=list[AdminInvestmentPlanResponse],
)
def admin_get_investment_plans(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return get_all_investment_plans(db)


# ============================================================
# GET SINGLE INVESTMENT PLAN
# ============================================================


@router.get(
    "/plans/{plan_id}",
    response_model=AdminInvestmentPlanResponse,
)
def admin_get_investment_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return get_investment_plan(
        db,
        plan_id,
    )


# ============================================================
# CREATE INVESTMENT PLAN
# ============================================================


@router.post(
    "/plans",
    response_model=AdminInvestmentPlanResponse,
    status_code=status.HTTP_201_CREATED,
)
def admin_create_investment_plan(
    data: AdminInvestmentPlanCreateRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return create_investment_plan(
        db,
        data,
    )


# ============================================================
# UPDATE INVESTMENT PLAN
# ============================================================


@router.patch(
    "/plans/{plan_id}",
    response_model=AdminInvestmentPlanResponse,
)
def admin_update_investment_plan(
    plan_id: int,
    data: AdminInvestmentPlanUpdateRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return update_investment_plan(
        db,
        plan_id,
        data,
    )


# ============================================================
# ACTIVATE / DEACTIVATE INVESTMENT PLAN
# ============================================================


@router.patch(
    "/plans/{plan_id}/status",
    response_model=AdminInvestmentPlanResponse,
)
def admin_set_investment_plan_status(
    plan_id: int,
    data: AdminInvestmentPlanStatusRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return set_investment_plan_status(
        db,
        plan_id,
        data.is_active,
    )
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import Investment
from app.models.investment_plan import InvestmentPlan


# ============================================================
# INVESTMENT PLANS
# ============================================================

def get_investment_plans(
    db: Session,
):
    statement = (
        select(InvestmentPlan)
        .order_by(
            InvestmentPlan.id.asc()
        )
    )

    return db.scalars(
        statement
    ).all()


def get_investment_plan(
    db: Session,
    plan_id: int,
):
    plan = db.scalar(
        select(InvestmentPlan).where(
            InvestmentPlan.id == plan_id
        )
    )

    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Investment plan not found.",
        )

    return plan


# ============================================================
# ACTIVATE PLAN
# ============================================================

def activate_investment_plan(
    db: Session,
    plan_id: int,
):
    plan = get_investment_plan(
        db=db,
        plan_id=plan_id,
    )

    if plan.is_active:
        raise HTTPException(
            status_code=409,
            detail="Investment plan is already active.",
        )

    plan.is_active = True

    db.commit()
    db.refresh(plan)

    return plan


# ============================================================
# DEACTIVATE PLAN
# ============================================================

def deactivate_investment_plan(
    db: Session,
    plan_id: int,
):
    plan = get_investment_plan(
        db=db,
        plan_id=plan_id,
    )

    if not plan.is_active:
        raise HTTPException(
            status_code=409,
            detail="Investment plan is already inactive.",
        )

    plan.is_active = False

    db.commit()
    db.refresh(plan)

    return plan


# ============================================================
# USER INVESTMENTS
# ============================================================

def get_admin_investments(
    db: Session,
    user_id: int | None = None,
    plan_id: int | None = None,
    status: str | None = None,
):
    statement = (
        select(Investment)
        .order_by(
            Investment.created_at.desc()
        )
    )

    if user_id is not None:
        statement = statement.where(
            Investment.user_id == user_id
        )

    if plan_id is not None:
        statement = statement.where(
            Investment.plan_id == plan_id
        )

    if status:
        statement = statement.where(
            Investment.status
            == status.upper().strip()
        )

    return db.scalars(
        statement
    ).all()


# ============================================================
# SINGLE INVESTMENT
# ============================================================

def get_admin_investment(
    db: Session,
    investment_id: int,
):
    investment = db.scalar(
        select(Investment).where(
            Investment.id == investment_id
        )
    )

    if not investment:
        raise HTTPException(
            status_code=404,
            detail="Investment not found.",
        )

    return investment
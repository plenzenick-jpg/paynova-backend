from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import InvestmentPlan
from app.schemas.admin_investment import (
    AdminInvestmentPlanCreateRequest,
    AdminInvestmentPlanUpdateRequest,
)


# ============================================================
# VALIDATION
# ============================================================


def validate_investment_plan_amounts(
    minimum_amount: Decimal,
    maximum_amount: Decimal | None,
) -> None:
    if maximum_amount is not None:
        if maximum_amount < minimum_amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Maximum investment amount cannot be "
                    "less than the minimum investment amount."
                ),
            )


# ============================================================
# GET ALL INVESTMENT PLANS
# ============================================================


def get_all_investment_plans(
    db: Session,
) -> list[InvestmentPlan]:
    result = db.execute(
        select(InvestmentPlan).order_by(
            InvestmentPlan.id.asc()
        )
    )

    return list(result.scalars().all())


# ============================================================
# GET SINGLE INVESTMENT PLAN
# ============================================================


def get_investment_plan(
    db: Session,
    plan_id: int,
) -> InvestmentPlan:
    plan = db.get(
        InvestmentPlan,
        plan_id,
    )

    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investment plan not found.",
        )

    return plan


# ============================================================
# CREATE INVESTMENT PLAN
# ============================================================


def create_investment_plan(
    db: Session,
    data: AdminInvestmentPlanCreateRequest,
) -> InvestmentPlan:
    name = data.name.strip()

    if not name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Investment plan name is required.",
        )

    # --------------------------------------------------------
    # CHECK DUPLICATE NAME
    # --------------------------------------------------------

    existing_plan = db.execute(
        select(InvestmentPlan).where(
            InvestmentPlan.name == name
        )
    ).scalar_one_or_none()

    if existing_plan:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "An investment plan with this name "
                "already exists."
            ),
        )

    # --------------------------------------------------------
    # VALIDATE AMOUNTS
    # --------------------------------------------------------

    validate_investment_plan_amounts(
        data.minimum_amount,
        data.maximum_amount,
    )

    # --------------------------------------------------------
    # CREATE
    # --------------------------------------------------------

    plan = InvestmentPlan(
        name=name,
        description=(
            data.description.strip()
            if data.description
            else None
        ),
        minimum_amount=data.minimum_amount,
        maximum_amount=data.maximum_amount,
        daily_profit=data.daily_profit,
        minimum_withdrawal=data.minimum_withdrawal,
        cycle_days=data.cycle_days,
        is_active=data.is_active,
    )

    db.add(plan)
    db.commit()
    db.refresh(plan)

    return plan


# ============================================================
# UPDATE INVESTMENT PLAN
# ============================================================


def update_investment_plan(
    db: Session,
    plan_id: int,
    data: AdminInvestmentPlanUpdateRequest,
) -> InvestmentPlan:
    plan = get_investment_plan(
        db,
        plan_id,
    )

    # --------------------------------------------------------
    # NAME
    # --------------------------------------------------------

    if data.name is not None:
        name = data.name.strip()

        if not name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Investment plan name is required.",
            )

        if name != plan.name:
            existing_plan = db.execute(
                select(InvestmentPlan).where(
                    InvestmentPlan.name == name,
                    InvestmentPlan.id != plan_id,
                )
            ).scalar_one_or_none()

            if existing_plan:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=(
                        "An investment plan with this name "
                        "already exists."
                    ),
                )

        plan.name = name

    # --------------------------------------------------------
    # DESCRIPTION
    # --------------------------------------------------------

    if data.description is not None:
        plan.description = (
            data.description.strip()
            or None
        )

    # --------------------------------------------------------
    # FINANCIAL VALUES
    # --------------------------------------------------------

    new_minimum_amount = (
        data.minimum_amount
        if data.minimum_amount is not None
        else plan.minimum_amount
    )

    new_maximum_amount = (
        data.maximum_amount
        if data.maximum_amount is not None
        else plan.maximum_amount
    )

    validate_investment_plan_amounts(
        new_minimum_amount,
        new_maximum_amount,
    )

    if data.minimum_amount is not None:
        plan.minimum_amount = data.minimum_amount

    if data.maximum_amount is not None:
        plan.maximum_amount = data.maximum_amount

    if data.daily_profit is not None:
        plan.daily_profit = data.daily_profit

    if data.minimum_withdrawal is not None:
        plan.minimum_withdrawal = (
            data.minimum_withdrawal
        )

    if data.cycle_days is not None:
        plan.cycle_days = data.cycle_days

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    if data.is_active is not None:
        plan.is_active = data.is_active

    db.commit()
    db.refresh(plan)

    return plan


# ============================================================
# ACTIVATE / DEACTIVATE INVESTMENT PLAN
# ============================================================


def set_investment_plan_status(
    db: Session,
    plan_id: int,
    is_active: bool,
) -> InvestmentPlan:
    plan = get_investment_plan(
        db,
        plan_id,
    )

    plan.is_active = is_active

    db.commit()
    db.refresh(plan)

    return plan
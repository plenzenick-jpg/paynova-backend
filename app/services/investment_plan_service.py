from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment_plan import InvestmentPlan


def get_active_investment_plans(
    db: Session,
):
    statement = (
        select(InvestmentPlan)
        .where(
            InvestmentPlan.is_active.is_(True)
        )
        .order_by(
            InvestmentPlan.minimum_amount.asc()
        )
    )

    return db.scalars(statement).all()


def get_investment_plan_by_id(
    db: Session,
    plan_id: int,
):
    return db.scalar(
        select(InvestmentPlan).where(
            InvestmentPlan.id == plan_id,
            InvestmentPlan.is_active.is_(True),
        )
    )
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment_plan import InvestmentPlan


INVESTMENT_PLANS = [
    {
        "name": "Starter",
        "description": "10-day starter investment cycle.",
        "minimum_amount": Decimal("2500.00"),
        "maximum_amount": Decimal("2500.00"),
        "daily_profit": Decimal("500.00"),
        "minimum_withdrawal": Decimal("4000.00"),
        "cycle_days": 10,
    },
    {
        "name": "Basic",
        "description": "15-day basic investment cycle.",
        "minimum_amount": Decimal("5000.00"),
        "maximum_amount": Decimal("5000.00"),
        "daily_profit": Decimal("1000.00"),
        "minimum_withdrawal": Decimal("6000.00"),
        "cycle_days": 15,
    },
    {
        "name": "Premium",
        "description": "20-day premium investment cycle.",
        "minimum_amount": Decimal("9500.00"),
        "maximum_amount": Decimal("9500.00"),
        "daily_profit": Decimal("2000.00"),
        "minimum_withdrawal": Decimal("8000.00"),
        "cycle_days": 20,
    },
    {
        "name": "Exclusive",
        "description": "25-day exclusive investment cycle.",
        "minimum_amount": Decimal("12000.00"),
        "maximum_amount": Decimal("12000.00"),
        "daily_profit": Decimal("2500.00"),
        "minimum_withdrawal": Decimal("10000.00"),
        "cycle_days": 25,
    },
]


def seed_investment_plans(db: Session):
    created = 0

    for plan_data in INVESTMENT_PLANS:
        existing_plan = db.scalar(
            select(InvestmentPlan).where(
                InvestmentPlan.name == plan_data["name"]
            )
        )

        if existing_plan:
            continue

        plan = InvestmentPlan(
            **plan_data,
            is_active=True,
        )

        db.add(plan)
        created += 1

    db.commit()

    return created
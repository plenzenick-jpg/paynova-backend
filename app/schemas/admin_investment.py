from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class AdminInvestmentPlanResponse(BaseModel):
    id: int
    name: str
    minimum_amount: Decimal
    maximum_amount: Decimal | None
    daily_profit: Decimal
    minimum_withdrawal: Decimal
    cycle_days: int
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True,
    )


class AdminInvestmentResponse(BaseModel):
    id: int
    user_id: int
    plan_id: int

    amount: Decimal
    daily_profit: Decimal
    cycle_days: int

    days_completed: int
    total_profit: Decimal

    status: str

    started_at: datetime
    next_payout_at: datetime | None
    ends_at: datetime
    completed_at: datetime | None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
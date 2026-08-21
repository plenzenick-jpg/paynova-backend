from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

class InvestmentCreateRequest(BaseModel):
    amount: Decimal = Field(
        ...,
        gt=Decimal("0.00"),
        decimal_places=2,
        description="Amount to invest.",
    )
# ============================================================
# INVESTMENT PLAN RESPONSE
# ============================================================

class InvestmentPlanResponse(BaseModel):
    id: int
    name: str
    description: str | None

    minimum_amount: Decimal
    maximum_amount: Decimal | None

    daily_profit: Decimal
    minimum_withdrawal: Decimal

    cycle_days: int
    is_active: bool

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


# ============================================================
# INVESTMENT RESPONSE
# ============================================================

class InvestmentResponse(BaseModel):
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

    model_config = ConfigDict(
        from_attributes=True,
    )
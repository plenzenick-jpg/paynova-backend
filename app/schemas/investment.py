from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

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


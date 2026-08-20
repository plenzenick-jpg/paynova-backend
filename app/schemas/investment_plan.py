from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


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
        from_attributes=True
    )
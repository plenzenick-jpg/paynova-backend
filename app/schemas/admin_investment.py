from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class AdminInvestmentPlanResponse(BaseModel):
    id: int
    name: str
    minimum_amount: Decimal
    maximum_amount: Decimal
    daily_profit: Decimal
    minimum_withdrawal: Decimal
    cycle_days: int
    is_active: bool


class AdminInvestmentResponse(BaseModel):
    id: int
    user_id: int
    plan_id: int
    amount: Decimal
    daily_profit: Decimal
    cycle_days: int
    status: str
    created_at: datetime
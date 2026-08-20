from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class InvestmentPayoutResponse(BaseModel):
    id: int
    investment_id: int
    user_id: int
    day_number: int
    amount: Decimal
    status: str
    paid_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
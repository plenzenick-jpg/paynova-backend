from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class AdminTransactionResponse(BaseModel):
    id: int
    user_id: int
    transaction_type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    status: str
    reference: str
    description: str | None
    created_at: datetime
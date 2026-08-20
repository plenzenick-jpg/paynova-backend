from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class WalletResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int

    main_balance: Decimal
    task_balance: Decimal
    investment_balance: Decimal
    available_balance: Decimal


class WalletDashboardResponse(BaseModel):
    main_balance: Decimal
    task_balance: Decimal
    investment_balance: Decimal

    total_balance: Decimal
    available_balance: Decimal

    pending_deposits: int
    pending_withdrawals: int
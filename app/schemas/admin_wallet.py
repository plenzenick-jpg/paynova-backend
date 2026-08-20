from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class AdminWalletAdjustmentRequest(BaseModel):
    amount: Decimal = Field(
        gt=0,
    )

    balance_type: str = Field(
        min_length=1,
        max_length=30,
    )

    reason: str = Field(
        min_length=1,
        max_length=1000,
    )


class AdminWalletResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    user_id: int

    main_balance: Decimal
    task_balance: Decimal
    investment_balance: Decimal
    available_balance: Decimal
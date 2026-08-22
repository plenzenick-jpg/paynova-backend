from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DepositAccountBase(BaseModel):
    bank_name: str = Field(
        min_length=2,
        max_length=100,
    )

    account_name: str = Field(
        min_length=2,
        max_length=150,
    )

    account_number: str = Field(
        min_length=5,
        max_length=50,
    )

    instructions: str | None = Field(
        default=None,
        max_length=2000,
    )


class DepositAccountUpdateRequest(
    DepositAccountBase
):
    is_active: bool = True


class DepositAccountResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    bank_name: str
    account_name: str
    account_number: str
    instructions: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# ADMIN INVESTMENT PLAN CREATE
# ============================================================


class AdminInvestmentPlanCreateRequest(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
    )

    minimum_amount: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
    )

    maximum_amount: Decimal | None = Field(
        default=None,
        gt=0,
        decimal_places=2,
    )

    daily_profit: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
    )

    minimum_withdrawal: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
    )

    cycle_days: int = Field(
        ...,
        gt=0,
    )

    is_active: bool = True


# ============================================================
# ADMIN INVESTMENT PLAN UPDATE
# ============================================================


class AdminInvestmentPlanUpdateRequest(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
    )

    minimum_amount: Decimal | None = Field(
        default=None,
        gt=0,
        decimal_places=2,
    )

    maximum_amount: Decimal | None = Field(
        default=None,
        gt=0,
        decimal_places=2,
    )

    daily_profit: Decimal | None = Field(
        default=None,
        gt=0,
        decimal_places=2,
    )

    minimum_withdrawal: Decimal | None = Field(
        default=None,
        gt=0,
        decimal_places=2,
    )

    cycle_days: int | None = Field(
        default=None,
        gt=0,
    )

    is_active: bool | None = None

# ============================================================
# ADMIN INVESTMENT PLAN STATUS
# ============================================================


class AdminInvestmentPlanStatusRequest(BaseModel):
    is_active: bool


# ============================================================
# ADMIN INVESTMENT PLAN RESPONSE
# ============================================================


class AdminInvestmentPlanResponse(BaseModel):
    id: int
    name: str
    description: str | None

    minimum_amount: Decimal
    maximum_amount: Decimal | None

    daily_profit: Decimal
    minimum_withdrawal: Decimal

    cycle_days: int
    is_active: bool

    created_at: str

    model_config = ConfigDict(
        from_attributes=True,
    )
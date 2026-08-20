from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# CREATE PLAN
# ============================================================

class TaskAccessPlanCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100,
    )

    description: str | None = None

    price: Decimal = Field(
        ge=750,
    )

    duration_days: int = Field(
        ge=1,
    )


# ============================================================
# UPDATE PLAN
# ============================================================

class TaskAccessPlanUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    description: str | None = None

    price: Decimal | None = Field(
        default=None,
        ge=750,
    )

    duration_days: int | None = Field(
        default=None,
        ge=1,
    )

    is_active: bool | None = None


# ============================================================
# RESPONSE
# ============================================================

class TaskAccessPlanAdminResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    name: str
    description: str | None

    price: Decimal
    duration_days: int

    is_active: bool

    created_at: datetime
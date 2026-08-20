from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


# ============================================================
# TASK ACCESS PLAN
# ============================================================

class TaskAccessPlanResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    name: str
    description: str | None = None
    price: Decimal
    duration_days: int
    is_active: bool
    created_at: datetime


# ============================================================
# USER TASK ACCESS
# ============================================================

class UserTaskAccessResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    user_id: int
    task_access_plan_id: int

    amount_paid: Decimal

    payment_reference: str | None

    is_active: bool

    activated_at: datetime | None
    expires_at: datetime | None

    created_at: datetime


# ============================================================
# PURCHASE REQUEST
# ============================================================

class TaskAccessPurchaseRequest(BaseModel):
    plan_id: int


# ============================================================
# PURCHASE RESPONSE
# ============================================================

class TaskAccessPurchaseResponse(BaseModel):
    message: str
    access: UserTaskAccessResponse
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


# ============================================================
# ADMIN USER RESPONSE
# ============================================================

class AdminUserResponse(BaseModel):
    id: int
    email: str

    first_name: str
    last_name: str

    role: str

    is_active: bool
    is_verified: bool

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


# ============================================================
# ADMIN USER LIST RESPONSE
# ============================================================

class AdminUserListResponse(BaseModel):
    items: list[AdminUserResponse]


# ============================================================
# ADMIN WALLET RESPONSE
# ============================================================

class AdminWalletResponse(BaseModel):
    id: int
    user_id: int

    main_balance: Decimal
    task_balance: Decimal
    investment_balance: Decimal
    available_balance: Decimal

    model_config = ConfigDict(
        from_attributes=True,
    )


# ============================================================
# ADMIN USER DETAILS RESPONSE
# ============================================================

class AdminUserDetailsResponse(BaseModel):
    user: AdminUserResponse
    wallet: AdminWalletResponse | None = None


# ============================================================
# USER STATUS RESPONSE
# ============================================================

class AdminUserStatusResponse(BaseModel):
    message: str
    user: AdminUserResponse
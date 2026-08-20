from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


# ============================================================
# CREATE ADMIN
# ============================================================

class CreateAdminRequest(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str


class CreateAdminResponse(BaseModel):
    message: str
    admin: "AdminUserResponse"


# ============================================================
# ADMIN USER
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
# USER LIST
# ============================================================

class AdminUserListResponse(BaseModel):
    items: list[AdminUserResponse]

    total: int

    page: int
    page_size: int

    total_pages: int


# ============================================================
# USER STATUS
# ============================================================

class AdminUserStatusResponse(BaseModel):
    message: str
    user: AdminUserResponse
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# SYSTEM SETTING RESPONSE
# ============================================================

class AdminSystemSettingResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    key: str
    value: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


# ============================================================
# CREATE SETTING
# ============================================================

class AdminSystemSettingCreateRequest(BaseModel):
    key: str = Field(
        min_length=1,
        max_length=100,
    )

    value: str | None = Field(
        default=None,
        max_length=5000,
    )

    is_active: bool = True


# ============================================================
# UPDATE SETTING
# ============================================================

class AdminSystemSettingUpdateRequest(BaseModel):
    value: str | None = Field(
        default=None,
        max_length=5000,
    )

    is_active: bool | None = None
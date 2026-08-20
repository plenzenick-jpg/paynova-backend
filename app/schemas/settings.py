from pydantic import BaseModel, Field


# ============================================================
# PROFILE
# ============================================================

class ProfileResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    telegram_username: str | None = None
    telegram_connected: bool
    is_verified: bool


class ProfileUpdateRequest(BaseModel):
    first_name: str = Field(
        min_length=1,
        max_length=100,
    )

    last_name: str = Field(
        min_length=1,
        max_length=100,
    )


class ProfileUpdateResponse(BaseModel):
    message: str
    profile: ProfileResponse


# ============================================================
# EMAIL CHANGE
# ============================================================

class EmailChangeRequest(BaseModel):
    new_email: str = Field(
        min_length=5,
        max_length=255,
    )


class EmailChangeVerifyRequest(BaseModel):
    token: str = Field(
        min_length=20,
        max_length=255,
    )


class EmailChangeResponse(BaseModel):
    message: str


# ============================================================
# SYSTEM SETTINGS
# ============================================================

class SystemSettingResponse(BaseModel):
    key: str
    value: str | None
    is_active: bool

    model_config = {
        "from_attributes": True
    }


class UpdateSettingRequest(BaseModel):
    value: str


class PublicSettingsResponse(BaseModel):
    settings: dict[str, str | None]
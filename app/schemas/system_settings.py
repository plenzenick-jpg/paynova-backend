from pydantic import BaseModel, ConfigDict


class SystemSettingResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    key: str
    value: str | None
    is_active: bool


class UpdateSettingRequest(BaseModel):
    value: str


class PublicSettingsResponse(BaseModel):
    settings: dict[str, str | None]
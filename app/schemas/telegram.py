from pydantic import BaseModel, ConfigDict


class TelegramConnectRequest(BaseModel):
    telegram_user_id: int
    telegram_username: str | None = None


class TelegramConnectionResponse(BaseModel):
    telegram_connected: bool
    telegram_user_id: int | None
    telegram_username: str | None

    model_config = ConfigDict(from_attributes=True)
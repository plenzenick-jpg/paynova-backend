from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.telegram import TelegramConnectionResponse

from app.services.telegram_service import (
    disconnect_telegram,
)

from app.services.telegram_connection_service import (
    create_connection_token,
)


router = APIRouter(
    prefix="/telegram",
    tags=["Telegram"],
)


@router.post(
    "/disconnect",
    response_model=TelegramConnectionResponse,
)
def disconnect(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = disconnect_telegram(
        db=db,
        user_id=current_user.id,
    )

    return TelegramConnectionResponse(
        telegram_connected=user.telegram_connected,
        telegram_user_id=user.telegram_user_id,
        telegram_username=user.telegram_username,
    )


@router.get(
    "/status",
    response_model=TelegramConnectionResponse,
)
def status(
    current_user: User = Depends(get_current_user),
):
    return TelegramConnectionResponse(
        telegram_connected=current_user.telegram_connected,
        telegram_user_id=current_user.telegram_user_id,
        telegram_username=current_user.telegram_username,
    )


@router.post("/connect-link")
def create_connect_link(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    token = create_connection_token(
        db=db,
        user_id=current_user.id,
    )

    return {
        "telegram_url": (
            f"https://t.me/{settings.telegram_bot_username}"
            f"?start={token}"
        ),
        "expires_in_minutes": 10,
    }
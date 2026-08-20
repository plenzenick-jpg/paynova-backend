from datetime import datetime, timedelta
from secrets import token_urlsafe

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.telegram_connection import TelegramConnectionToken
from app.models.user import User


TOKEN_EXPIRY_MINUTES = 10


def create_connection_token(
    db: Session,
    user_id: int,
) -> str:
    # Invalidate existing unused tokens for this user
    existing_tokens = db.scalars(
        select(TelegramConnectionToken).where(
            TelegramConnectionToken.user_id == user_id,
            TelegramConnectionToken.used_at.is_(None),
        )
    ).all()

    for connection_token in existing_tokens:
        connection_token.used_at = datetime.utcnow()

    token = f"connect_{token_urlsafe(32)}"

    connection = TelegramConnectionToken(
        user_id=user_id,
        token=token,
        expires_at=datetime.utcnow()
        + timedelta(minutes=TOKEN_EXPIRY_MINUTES),
    )

    db.add(connection)
    db.commit()

    return token


def connect_user_from_telegram(
    db: Session,
    token: str,
    telegram_user_id: int,
    telegram_username: str | None,
):
    connection = db.scalar(
        select(TelegramConnectionToken).where(
            TelegramConnectionToken.token == token,
        )
    )

    if not connection:
        raise HTTPException(
            status_code=400,
            detail="Invalid Telegram connection token.",
        )

    if connection.used_at is not None:
        raise HTTPException(
            status_code=400,
            detail="This Telegram connection token has already been used.",
        )

    if datetime.utcnow() > connection.expires_at:
        raise HTTPException(
            status_code=400,
            detail="This Telegram connection token has expired.",
        )

    user = db.get(User, connection.user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="PayNova user not found.",
        )

    existing_user = db.scalar(
        select(User).where(
            User.telegram_user_id == telegram_user_id,
            User.id != user.id,
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="This Telegram account is already connected to another PayNova account.",
        )

    user.telegram_user_id = telegram_user_id
    user.telegram_username = telegram_username
    user.telegram_connected = True

    connection.used_at = datetime.utcnow()

    db.commit()
    db.refresh(user)

    return user
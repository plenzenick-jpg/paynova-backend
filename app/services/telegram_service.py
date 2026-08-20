from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User


def connect_telegram(
    db: Session,
    user_id: int,
    telegram_user_id: int,
    telegram_username: str | None = None,
):
    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    # Prevent one Telegram account from being linked
    # to multiple PayNova accounts.
    existing_user = (
        db.query(User)
        .filter(
            User.telegram_user_id == telegram_user_id,
            User.id != user_id,
        )
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="This Telegram account is already connected to another PayNova account.",
        )

    user.telegram_user_id = telegram_user_id
    user.telegram_username = telegram_username
    user.telegram_connected = True

    db.commit()
    db.refresh(user)

    return user


def disconnect_telegram(
    db: Session,
    user_id: int,
):
    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    user.telegram_user_id = None
    user.telegram_username = None
    user.telegram_connected = False

    db.commit()
    db.refresh(user)

    return user
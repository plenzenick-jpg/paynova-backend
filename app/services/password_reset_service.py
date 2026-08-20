import hashlib
import secrets

from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.password_reset_token import PasswordResetToken
from app.models.user import User
from app.core.security import hash_password
from app.services.email_service import (
    send_password_reset_email,
)
from app.core.security import (
    hash_password,
    verify_password,
)
RESET_REQUEST_COOLDOWN_MINUTES = 2
RESET_TOKEN_EXPIRY_MINUTES = 15


def generate_reset_token() -> str:
    return secrets.token_urlsafe(48)


def hash_reset_token(token: str) -> str:
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def request_password_reset(
    db: Session,
    email: str,
):
    user = db.scalar(
        select(User).where(
            User.email == email
        )
    )

    # IMPORTANT:
    # Don't reveal whether the email exists.
    if not user:
        return None

    now = datetime.utcnow()

    # Invalidate existing unused tokens.
    existing_tokens = db.scalars(
        select(PasswordResetToken).where(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.expires_at > now,
        )
    ).all()

    for existing in existing_tokens:
        existing.used_at = now

    raw_token = generate_reset_token()

    token = PasswordResetToken(
        user_id=user.id,
        token_hash=hash_reset_token(raw_token),
        expires_at=(
            now
            + timedelta(
                minutes=RESET_TOKEN_EXPIRY_MINUTES
            )
        ),
    )

    recent_token = db.scalar(
        select(PasswordResetToken)
        .where(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.created_at
            >= (
                datetime.utcnow()
                - timedelta(
                    minutes=RESET_REQUEST_COOLDOWN_MINUTES
                )
            ),
        )
    )

    if recent_token:
        return None

    db.add(token)
    db.commit()

    send_password_reset_email(
        to_email=user.email,
        reset_token=raw_token,
    )

    return {
        "user": user,
    }

def reset_password(
    db: Session,
    token: str,
    new_password: str,
    confirm_password: str,
):
    if new_password != confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match.",
        )

    token_hash = hash_reset_token(token)

    reset_token = db.scalar(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash
            == token_hash,
            PasswordResetToken.used_at.is_(None),
        )
    )

    if not reset_token:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired reset token.",
        )

    if reset_token.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired reset token.",
        )

    user = db.get(
        User,
        reset_token.user_id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    user.password_hash = hash_password(
        new_password
    )
    now = datetime.utcnow()

    tokens = db.scalars(
        select(PasswordResetToken).where(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used_at.is_(None),
        )
    ).all()

    for existing_token in tokens:
        existing_token.used_at = now

    reset_token.used_at = datetime.utcnow()

    db.commit()

    return user

def change_password(
    db: Session,
    user: User,
    current_password: str,
    new_password: str,
    confirm_password: str,
):
    if not verify_password(
        current_password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect.",
        )

    if new_password != confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match.",
        )

    if current_password == new_password:
        raise HTTPException(
            status_code=400,
            detail=(
                "New password must be different "
                "from your current password."
            ),
        )

    user.password_hash = hash_password(
        new_password
    )

    # Invalidate all existing password reset tokens.
    tokens = db.scalars(
        select(PasswordResetToken).where(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used_at.is_(None),
        )
    ).all()

    now = datetime.utcnow()

    for token in tokens:
        token.used_at = now

    db.commit()
    db.refresh(user)

    return user
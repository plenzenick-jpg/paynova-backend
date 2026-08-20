import hashlib
import secrets
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.email_change_token import EmailChangeToken
from app.models.user import User
from app.services.email_service import send_email


EMAIL_CHANGE_TOKEN_MINUTES = 15


def generate_email_change_token() -> str:
    return secrets.token_urlsafe(32)


def request_email_change(
    db: Session,
    user: User,
    new_email: str,
):
    new_email = new_email.strip().lower()

    if new_email == user.email.lower():
        raise HTTPException(
            status_code=400,
            detail="This is already your current email address.",
        )

    existing_user = db.scalar(
        select(User).where(
            User.email == new_email
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="This email address is already in use.",
        )

    # Invalidate previous pending requests.
    existing_tokens = db.scalars(
        select(EmailChangeToken).where(
            EmailChangeToken.user_id == user.id,
            EmailChangeToken.used_at.is_(None),
        )
    ).all()

    now = datetime.utcnow()

    for existing_token in existing_tokens:
        existing_token.used_at = now

    raw_token = generate_email_change_token()

    token_hash = hashlib.sha256(
        raw_token.encode()
    ).hexdigest()

    token = EmailChangeToken(
        user_id=user.id,
        new_email=new_email,
        token_hash=token_hash,
        expires_at=(
            now
            + timedelta(
                minutes=EMAIL_CHANGE_TOKEN_MINUTES
            )
        ),
    )

    db.add(token)
    db.commit()

    verification_url = (
        f"{settings.frontend_url}"
        f"/verify-email-change?token={raw_token}"
    )

    email_sent = send_email(
        to_email=new_email,
        subject="Confirm your PayNova email change",
        body=f"""
Hello {user.first_name},

Someone requested to change the email address
associated with your PayNova account.

Click the link below to confirm the new email:

{verification_url}

This link expires in 15 minutes.

If you did not request this change, please secure
your PayNova account immediately.

PayNova
""",
    )

    if not email_sent:
        token.used_at = datetime.utcnow()
        db.commit()

        raise HTTPException(
            status_code=503,
            detail="Unable to send verification email.",
        )

    return {
        "message": (
            "A verification link has been sent "
            "to your new email address."
        )
    }


def verify_email_change(
    db: Session,
    token_value: str,
):
    token_hash = hashlib.sha256(
        token_value.encode()
    ).hexdigest()

    token = db.scalar(
        select(EmailChangeToken).where(
            EmailChangeToken.token_hash == token_hash,
            EmailChangeToken.used_at.is_(None),
        )
    )

    if not token:
        raise HTTPException(
            status_code=400,
            detail="Invalid or already used verification link.",
        )

    if token.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=400,
            detail="Verification link has expired.",
        )

    user = db.get(
        User,
        token.user_id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User account not found.",
        )

    existing_user = db.scalar(
        select(User).where(
            User.email == token.new_email,
            User.id != user.id,
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="This email address is already in use.",
        )

    user.email = token.new_email

    # Invalidate existing JWT sessions.
    user.token_version += 1

    token.used_at = datetime.utcnow()

    db.commit()
    db.refresh(user)

    return {
        "message": "Email address changed successfully."
    }
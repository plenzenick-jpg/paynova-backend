from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    hash_password,
    verify_password,
)
from app.models.user import User


def ensure_owner_account(
    db: Session,
):
    """
    Ensure the configured PayNova owner account exists
    and matches the configured owner credentials.
    """

    email = settings.owner_email.strip().lower()

    if not email:
        raise RuntimeError(
            "OWNER_EMAIL is not configured."
        )

    if not settings.owner_password:
        raise RuntimeError(
            "OWNER_PASSWORD is not configured."
        )

    user = db.scalar(
        select(User).where(
            User.email == email
        )
    )

    # ========================================================
    # CREATE OWNER
    # ========================================================

    if not user:

        user = User(
            email=email,
            password_hash=hash_password(
                settings.owner_password
            ),
            first_name=settings.owner_first_name,
            last_name=settings.owner_last_name,
            role="OWNER",
            is_active=True,
            is_verified=True,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    # ========================================================
    # EXISTING ACCOUNT
    # ========================================================

    changed = False

    # --------------------------------------------------------
    # OWNER ROLE
    # --------------------------------------------------------

    if user.role != "OWNER":
        user.role = "OWNER"
        changed = True

    # --------------------------------------------------------
    # ACTIVE STATUS
    # --------------------------------------------------------

    if not user.is_active:
        user.is_active = True
        changed = True

    # --------------------------------------------------------
    # VERIFIED STATUS
    # --------------------------------------------------------

    if not user.is_verified:
        user.is_verified = True
        changed = True

    # --------------------------------------------------------
    # OWNER NAME
    # --------------------------------------------------------

    if user.first_name != settings.owner_first_name:
        user.first_name = settings.owner_first_name
        changed = True

    if user.last_name != settings.owner_last_name:
        user.last_name = settings.owner_last_name
        changed = True

    # --------------------------------------------------------
    # OWNER PASSWORD
    # --------------------------------------------------------

    if not verify_password(
        settings.owner_password,
        user.password_hash,
    ):
        user.password_hash = hash_password(
            settings.owner_password
        )

        # Invalidate previously issued tokens.
        user.token_version += 1

        changed = True

    # --------------------------------------------------------
    # SAVE CHANGES
    # --------------------------------------------------------

    if changed:
        db.commit()
        db.refresh(user)

    return user
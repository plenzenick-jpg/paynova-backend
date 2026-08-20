from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.wallet import Wallet


# ============================================================
# GET USERS
# ============================================================

def get_admin_users(
    db: Session,
    search: str | None = None,
):
    statement = (
        select(User)
        .order_by(
            User.created_at.desc()
        )
    )

    if search:
        search_value = (
            f"%{search.strip().lower()}%"
        )

        statement = statement.where(
            or_(
                User.email.ilike(search_value),
                User.first_name.ilike(search_value),
                User.last_name.ilike(search_value),
            )
        )

    return db.scalars(
        statement
    ).all()


# ============================================================
# GET SINGLE USER
# ============================================================

def get_admin_user(
    db: Session,
    user_id: int,
):
    user = db.scalar(
        select(User).where(
            User.id == user_id
        )
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    return user


# ============================================================
# ACTIVATE USER
# ============================================================

def activate_user(
    db: Session,
    user_id: int,
):
    user = get_admin_user(
        db=db,
        user_id=user_id,
    )

    if user.is_active:
        raise HTTPException(
            status_code=409,
            detail="User is already active.",
        )

    user.is_active = True

    db.commit()
    db.refresh(user)

    return user


# ============================================================
# DEACTIVATE USER
# ============================================================

def deactivate_user(
    db: Session,
    user_id: int,
    current_admin_id: int,
):
    user = get_admin_user(
        db=db,
        user_id=user_id,
    )

    if user.id == current_admin_id:
        raise HTTPException(
            status_code=400,
            detail="You cannot deactivate your own account.",
        )

    if user.role == "OWNER":
        raise HTTPException(
            status_code=403,
            detail="The owner account cannot be deactivated.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=409,
            detail="User is already inactive.",
        )

    user.is_active = False

    # Invalidate all existing login sessions.
    user.token_version += 1

    db.commit()
    db.refresh(user)

    return user

# ============================================================
# USER DETAILS
# ============================================================

def get_user_details(
    db: Session,
    user_id: int,
):
    user = get_admin_user(
        db=db,
        user_id=user_id,
    )

    wallet = db.scalar(
        select(Wallet).where(
            Wallet.user_id == user.id
        )
    )

    return {
        "user": user,
        "wallet": wallet,
    }
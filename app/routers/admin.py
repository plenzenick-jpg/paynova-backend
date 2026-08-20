from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.roles import require_role
from app.core.security import create_access_token, hash_password

from app.models.user import User

from app.schemas.admin_dashboard import (
    AdminDashboardResponse,
)
from app.schemas.admin import CreateAdminResponse
from app.schemas.admin_user import (
    AdminUserDetailsResponse,
    AdminUserListResponse,
    AdminUserStatusResponse,
)

from app.services.admin_dashboard_service import (
    get_admin_dashboard_stats,
)

from app.services.admin_user_service import (
    activate_user,
    deactivate_user,
    get_admin_users,
    get_user_details,
)


router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
)


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@router.get(
    "/dashboard",
    response_model=AdminDashboardResponse,
)
def admin_dashboard(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_dashboard_stats(
        db=db,
    )


# ============================================================
# CREATE ADMIN
# ============================================================

@router.post(
    "/create-admin",
    response_model=CreateAdminResponse,
)
def create_admin(
    data: CreateAdminRequest,
    current_owner: User = Depends(
        require_role("OWNER")
    ),
    db: Session = Depends(get_db),
):
    email = data.email.lower().strip()

    existing_user = (
        db.query(User)
        .filter(
            User.email == email
        )
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail=(
                "A user with this email "
                "already exists."
            ),
        )

    admin = User(
        email=email,
        password_hash=hash_password(
            data.password
        ),
        first_name=data.first_name.strip(),
        last_name=data.last_name.strip(),
        role="ADMIN",
        is_active=True,
        is_verified=True,
    )

    db.add(admin)
    db.commit()
    db.refresh(admin)

    return {
        "message": "Admin created successfully.",
        "admin": admin,
    }

# ============================================================
# GET ALL USERS
# ============================================================

@router.get(
    "/users",
    response_model=AdminUserListResponse,
)
def get_users(
    search: str | None = Query(
        default=None,
        max_length=100,
    ),
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    users = get_admin_users(
        db=db,
        search=search,
    )

    return {
        "items": users,
    }


# ============================================================
# GET SINGLE USER DETAILS
# ============================================================

@router.get(
    "/users/{user_id}",
    response_model=AdminUserDetailsResponse,
)
def get_user(
    user_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_user_details(
        db=db,
        user_id=user_id,
    )


# ============================================================
# ACTIVATE USER
# ============================================================

@router.patch(
    "/users/{user_id}/activate",
    response_model=AdminUserStatusResponse,
)
def activate_user_account(
    user_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    user = activate_user(
        db=db,
        user_id=user_id,
    )

    return {
        "message": "User account activated successfully.",
        "user": user,
    }


# ============================================================
# DEACTIVATE USER
# ============================================================

@router.patch(
    "/users/{user_id}/deactivate",
    response_model=AdminUserStatusResponse,
)
def deactivate_user_account(
    user_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    user = deactivate_user(
        db=db,
        user_id=user_id,
        current_admin_id=current_user.id,
    )

    return {
        "message": "User account deactivated successfully.",
        "user": user,
    }
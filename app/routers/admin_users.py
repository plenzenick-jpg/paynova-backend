from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.admin_user import (
    AdminUserResponse,
    AdminUserDetailsResponse,
)

from app.services.admin_user_service import (
    get_admin_users,
    get_user_details,
    activate_user,
    deactivate_user,
)


router = APIRouter(
    prefix="/admin/users",
    tags=["Admin Users"],
)


# ============================================================
# LIST USERS
# ============================================================

@router.get(
    "",
    response_model=list[AdminUserResponse],
)
def list_users(
    search: str | None = None,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_users(
        db=db,
        search=search,
    )


# ============================================================
# GET USER DETAILS
# ============================================================

@router.get(
    "/{user_id}",
    response_model=AdminUserDetailsResponse,
)
def user_details(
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

@router.post(
    "/{user_id}/activate",
    response_model=AdminUserResponse,
)
def activate_user_endpoint(
    user_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return activate_user(
        db=db,
        user_id=user_id,
    )


# ============================================================
# DEACTIVATE USER
# ============================================================

@router.post(
    "/{user_id}/deactivate",
    response_model=AdminUserResponse,
)
def deactivate_user_endpoint(
    user_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return deactivate_user(
        db=db,
        user_id=user_id,
        current_admin_id=current_user.id,
    )
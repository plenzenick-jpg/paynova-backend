from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.system_settings import (
    SystemSettingsResponse,
    SystemSettingsUpdateRequest,
    SystemSettingsUpdateResponse,
)

from app.services.system_settings_service import (
    get_system_settings,
    update_system_settings,
)


router = APIRouter(
    prefix="/admin/settings",
    tags=["Admin Settings"],
)


# ============================================================
# GET SYSTEM SETTINGS
# ============================================================

@router.get(
    "",
    response_model=SystemSettingsResponse,
)
def get_admin_settings(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_system_settings(db)


# ============================================================
# UPDATE SYSTEM SETTINGS
# ============================================================

@router.patch(
    "",
    response_model=SystemSettingsUpdateResponse,
)
def update_admin_settings(
    data: SystemSettingsUpdateRequest,
    current_user: User = Depends(
        require_role("OWNER")
    ),
    db: Session = Depends(get_db),
):
    """
    Update global PayNova application settings.

    Sensitive system configuration is OWNER-only.
    """

    settings = update_system_settings(
        db=db,
        data=data,
    )

    return {
        "message": "System settings updated successfully.",
        "settings": settings,
    }
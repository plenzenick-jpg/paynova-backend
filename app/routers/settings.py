from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.roles import require_role

from app.models.user import User

from app.schemas.system_settings import (
    SystemSettingsResponse,
    SystemSettingsUpdateRequest,
)

from app.services.system_settings_service import (
    get_system_settings,
    update_system_settings,
)


router = APIRouter(
    prefix="/settings",
    tags=["System Settings"],
)


# ============================================================
# PUBLIC SETTINGS
# ============================================================

@router.get(
    "/public",
)
def public_settings(
    db: Session = Depends(get_db),
):
    """
    Return safe settings that the frontend can use.
    """

    settings = get_system_settings(db)

    return {
        "settings": {
            "site_name": settings.site_name,
            "support_email": settings.support_email,
            "support_phone": settings.support_phone,

            "maintenance": settings.maintenance,
            "maintenance_message": settings.maintenance_message,

            "registration_enabled": settings.registration_enabled,
            "email_verification_required": (
                settings.email_verification_required
            ),

            "deposits_enabled": settings.deposits_enabled,

            "withdrawals_enabled": (
                settings.withdrawals_enabled
            ),

            "investments_enabled": (
                settings.investments_enabled
            ),

            "tasks_enabled": settings.tasks_enabled,

            "referrals_enabled": (
                settings.referrals_enabled
            ),

            "signup_bonus_enabled": (
                settings.signup_bonus_enabled
            ),
        }
    }


# ============================================================
# ADMIN - GET SETTINGS
# ============================================================

@router.get(
    "/admin",
    response_model=SystemSettingsResponse,
)
def admin_get_settings(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_system_settings(db)


# ============================================================
# ADMIN - UPDATE SETTINGS
# ============================================================

@router.patch(
    "/admin",
    response_model=SystemSettingsResponse,
)
def admin_update_settings(
    data: SystemSettingsUpdateRequest,
    current_user: User = Depends(
        require_role("OWNER")
    ),
    db: Session = Depends(get_db),
):
    return update_system_settings(
        db=db,
        data=data,
    )
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.system_settings import (
    SystemSettingResponse,
    UpdateSettingRequest,
    PublicSettingsResponse,
)

from app.services.settings_service import (
    get_all_settings,
    get_public_settings,
    set_setting,
    initialize_default_settings,
)


router = APIRouter(
    prefix="/settings",
    tags=["System Settings"],
)


# ============================================================
# ADMIN CHECK
# ============================================================

def require_admin(
    current_user: User,
):
    if current_user.role not in {
        "OWNER",
        "ADMIN",
    }:
        raise HTTPException(
            status_code=403,
            detail="Admin access required.",
        )

    return current_user


# ============================================================
# PUBLIC SETTINGS
# ============================================================

@router.get(
    "/public",
    response_model=PublicSettingsResponse,
)
def public_settings(
    db: Session = Depends(get_db),
):
    settings = get_public_settings(
        db=db,
    )

    return {
        "settings": settings,
    }


# ============================================================
# ADMIN - GET ALL SETTINGS
# ============================================================

@router.get(
    "/admin",
    response_model=list[SystemSettingResponse],
)
def admin_get_settings(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    return get_all_settings(
        db=db,
    )


# ============================================================
# ADMIN - UPDATE SETTING
# ============================================================

@router.put(
    "/admin/{key}",
    response_model=SystemSettingResponse,
)
def admin_update_setting(
    key: str,
    data: UpdateSettingRequest,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    value = data.value

    setting = set_setting(
        db=db,
        key=key,
        value=value,
    )

    return setting
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.system_setting import SystemSetting


# ============================================================
# GET ALL SETTINGS
# ============================================================

def get_system_settings(
    db: Session,
):
    statement = (
        select(SystemSetting)
        .order_by(
            SystemSetting.key.asc()
        )
    )

    return db.scalars(
        statement
    ).all()


# ============================================================
# GET SINGLE SETTING
# ============================================================

def get_system_setting(
    db: Session,
    setting_id: int,
):
    setting = db.scalar(
        select(SystemSetting).where(
            SystemSetting.id == setting_id
        )
    )

    if not setting:
        raise HTTPException(
            status_code=404,
            detail="System setting not found.",
        )

    return setting


# ============================================================
# GET SETTING BY KEY
# ============================================================

def get_setting_by_key(
    db: Session,
    key: str,
):
    key = key.strip().lower()

    setting = db.scalar(
        select(SystemSetting).where(
            SystemSetting.key == key
        )
    )

    return setting


# ============================================================
# CREATE SETTING
# ============================================================

def create_system_setting(
    db: Session,
    key: str,
    value: str | None,
    is_active: bool,
):
    key = key.strip().lower()

    if not key:
        raise HTTPException(
            status_code=400,
            detail="Setting key is required.",
        )

    existing = get_setting_by_key(
        db=db,
        key=key,
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="A setting with this key already exists.",
        )

    setting = SystemSetting(
        key=key,
        value=value,
        is_active=is_active,
    )

    db.add(setting)
    db.commit()
    db.refresh(setting)

    return setting


# ============================================================
# UPDATE SETTING
# ============================================================

def update_system_setting(
    db: Session,
    setting_id: int,
    value: str | None,
    is_active: bool | None,
):
    setting = get_system_setting(
        db=db,
        setting_id=setting_id,
    )

    setting.value = value

    if is_active is not None:
        setting.is_active = is_active

    db.commit()
    db.refresh(setting)

    return setting


# ============================================================
# DELETE SETTING
# ============================================================

def delete_system_setting(
    db: Session,
    setting_id: int,
):
    setting = get_system_setting(
        db=db,
        setting_id=setting_id,
    )

    db.delete(setting)
    db.commit()

    return {
        "message": "System setting deleted successfully."
    }
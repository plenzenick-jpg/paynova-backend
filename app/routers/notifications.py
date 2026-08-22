from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.notification import Notification

from app.schemas.notification import (
    NotificationResponse,
    NotificationUnreadCountResponse,
    NotificationMarkAllReadResponse,
    NotificationDeleteResponse,
    NotificationDeleteReadResponse,
    NotificationPreferencesResponse,
    NotificationPreferencesUpdateRequest,
)

from app.services.notification_preferences_service import (
    get_or_create_notification_preferences,
    update_notification_preferences,
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


# ============================================================
# GET NOTIFICATIONS
# ============================================================

@router.get(
    "",
    response_model=list[NotificationResponse],
)
def get_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Notification)
        .filter(
            Notification.user_id == current_user.id
        )
        .order_by(Notification.created_at.desc())
        .all()
    )


# ============================================================
# UNREAD COUNT
# ============================================================

@router.get(
    "/unread-count",
    response_model=NotificationUnreadCountResponse,
)
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    count = (
        db.query(Notification)
        .filter(
            Notification.user_id == current_user.id,
            Notification.is_read.is_(False),
        )
        .count()
    )

    return {
        "unread_count": count,
    }


# ============================================================
# MARK ONE AS READ
# ============================================================

@router.patch(
    "/{notification_id}/read",
)
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    notification = (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == current_user.id,
        )
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found.",
        )

    notification.is_read = True

    db.commit()

    return {
        "message": "Notification marked as read.",
    }


# ============================================================
# MARK ALL AS READ
# ============================================================

@router.patch(
    "/read-all",
    response_model=NotificationMarkAllReadResponse,
)
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    updated = (
        db.query(Notification)
        .filter(
            Notification.user_id == current_user.id,
            Notification.is_read.is_(False),
        )
        .update(
            {
                Notification.is_read: True,
            },
            synchronize_session=False,
        )
    )

    db.commit()

    return {
        "message": "All notifications marked as read.",
        "updated": updated,
    }


# ============================================================
# DELETE ONE
# ============================================================

@router.delete(
    "/{notification_id}",
    response_model=NotificationDeleteResponse,
)
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    notification = (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == current_user.id,
        )
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found.",
        )

    db.delete(notification)
    db.commit()

    return {
        "message": "Notification deleted.",
    }


# ============================================================
# DELETE READ NOTIFICATIONS
# ============================================================

@router.delete(
    "/read",
    response_model=NotificationDeleteReadResponse,
)
def delete_read_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = (
        db.query(Notification)
        .filter(
            Notification.user_id == current_user.id,
            Notification.is_read.is_(True),
        )
        .delete(
            synchronize_session=False,
        )
    )

    db.commit()

    return {
        "message": "Read notifications deleted.",
        "deleted": deleted,
    }


# ============================================================
# GET PREFERENCES
# ============================================================

@router.get(
    "/preferences",
    response_model=NotificationPreferencesResponse,
)
def get_notification_preferences(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    preferences = get_or_create_notification_preferences(
        db,
        current_user.id,
    )

    return {
        "emailNotifications": preferences.email_notifications,
        "transactionAlerts": preferences.transaction_alerts,
        "securityAlerts": True,
        "taskNotifications": preferences.task_notifications,
    }


# ============================================================
# UPDATE PREFERENCES
# ============================================================

@router.put(
    "/preferences",
    response_model=NotificationPreferencesResponse,
)
def update_preferences(
    payload: NotificationPreferencesUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    preferences = update_notification_preferences(
        db=db,
        user_id=current_user.id,
        email_notifications=payload.emailNotifications,
        transaction_alerts=payload.transactionAlerts,
        task_notifications=payload.taskNotifications,
    )

    return {
        "emailNotifications": preferences.email_notifications,
        "transactionAlerts": preferences.transaction_alerts,
        "securityAlerts": True,
        "taskNotifications": preferences.task_notifications,
    }
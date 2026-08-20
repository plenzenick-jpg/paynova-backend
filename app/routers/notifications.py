from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.notification import (
    NotificationResponse,
    NotificationUnreadCountResponse,
    NotificationMarkAllReadResponse,
    NotificationDeleteResponse,
    NotificationDeleteReadResponse,
)

from app.services.notification_service import (
    get_user_notifications,
    get_unread_notification_count,
    mark_notification_as_read,
    mark_all_notifications_as_read,
    delete_notification,
    delete_read_notifications,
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
def notifications(
    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    offset: int = Query(
        default=0,
        ge=0,
    ),
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return get_user_notifications(
        db=db,
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )


# ============================================================
# UNREAD COUNT
# ============================================================

@router.get(
    "/unread-count",
    response_model=NotificationUnreadCountResponse,
)
def unread_notification_count(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    count = get_unread_notification_count(
        db=db,
        user_id=current_user.id,
    )

    return {
        "unread_count": count,
    }


# ============================================================
# MARK ONE AS READ
# ============================================================

@router.patch(
    "/{notification_id}/read",
    response_model=NotificationResponse,
)
def mark_as_read(
    notification_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return mark_notification_as_read(
        db=db,
        user_id=current_user.id,
        notification_id=notification_id,
    )


# ============================================================
# MARK ALL AS READ
# ============================================================

@router.patch(
    "/read-all",
    response_model=NotificationMarkAllReadResponse,
)
def mark_all_as_read(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return mark_all_notifications_as_read(
        db=db,
        user_id=current_user.id,
    )


# ============================================================
# DELETE ONE
# ============================================================

@router.delete(
    "/{notification_id}",
    response_model=NotificationDeleteResponse,
)
def delete_one(
    notification_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return delete_notification(
        db=db,
        user_id=current_user.id,
        notification_id=notification_id,
    )


# ============================================================
# DELETE READ NOTIFICATIONS
# ============================================================

@router.delete(
    "/read",
    response_model=NotificationDeleteReadResponse,
)
def delete_read(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return delete_read_notifications(
        db=db,
        user_id=current_user.id,
    )
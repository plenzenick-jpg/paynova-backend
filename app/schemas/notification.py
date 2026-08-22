from datetime import datetime

from pydantic import BaseModel, ConfigDict


# ============================================================
# NOTIFICATION RESPONSE
# ============================================================

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    type: str
    title: str
    message: str
    reference_type: str | None = None
    reference_id: int | None = None
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


# ============================================================
# UNREAD COUNT
# ============================================================

class NotificationUnreadCountResponse(BaseModel):
    unread_count: int


# ============================================================
# MARK ALL READ
# ============================================================

class NotificationMarkAllReadResponse(BaseModel):
    message: str
    updated: int


# ============================================================
# DELETE
# ============================================================

class NotificationDeleteResponse(BaseModel):
    message: str


class NotificationDeleteReadResponse(BaseModel):
    message: str
    deleted: int


# ============================================================
# NOTIFICATION PREFERENCES
# ============================================================

class NotificationPreferencesResponse(BaseModel):
    emailNotifications: bool
    transactionAlerts: bool
    securityAlerts: bool
    taskNotifications: bool


class NotificationPreferencesUpdateRequest(BaseModel):
    emailNotifications: bool
    transactionAlerts: bool
    securityAlerts: bool = True
    taskNotifications: bool
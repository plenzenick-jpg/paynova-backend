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
# UNREAD COUNT RESPONSE
# ============================================================

class NotificationUnreadCountResponse(BaseModel):
    unread_count: int


# ============================================================
# MARK ALL READ RESPONSE
# ============================================================

class NotificationMarkAllReadResponse(BaseModel):
    message: str
    updated: int


# ============================================================
# DELETE RESPONSE
# ============================================================

class NotificationDeleteResponse(BaseModel):
    message: str

# ============================================================
# DELETE READ NOTIFICATIONS RESPONSE
# ============================================================

class NotificationDeleteReadResponse(BaseModel):
    message: str
    deleted: int
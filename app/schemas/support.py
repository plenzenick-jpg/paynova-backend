from datetime import datetime

from pydantic import BaseModel, Field


class CreateSupportTicketRequest(BaseModel):
    category: str = Field(
        min_length=1,
        max_length=50,
    )

    subject: str = Field(
        min_length=3,
        max_length=150,
    )

    message: str = Field(
        min_length=10,
        max_length=5000,
    )


class SupportTicketReplyRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=5000,
    )


class SupportTicketStatusRequest(BaseModel):
    status: str = Field(
        min_length=1,
        max_length=30,
    )


class SupportTicketPriorityRequest(BaseModel):
    priority: str = Field(
        min_length=1,
        max_length=20,
    )


class SupportMessageResponse(BaseModel):
    id: int
    ticket_id: int
    sender_id: int
    sender_role: str
    message: str
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }


class SupportTicketResponse(BaseModel):
    id: int
    user_id: int
    assigned_to: int | None
    category: str
    subject: str
    message: str
    status: str
    priority: str
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    closed_at: datetime | None

    model_config = {
        "from_attributes": True,
    }


class SupportTicketDetailResponse(SupportTicketResponse):
    messages: list[SupportMessageResponse] = []


class SupportTicketListResponse(BaseModel):
    id: int
    user_id: int
    category: str
    subject: str
    status: str
    priority: str
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
    }
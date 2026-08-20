from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.support import (
    SupportMessageResponse,
    SupportTicketDetailResponse,
    SupportTicketListResponse,
    SupportTicketPriorityRequest,
    SupportTicketReplyRequest,
    SupportTicketResponse,
    SupportTicketStatusRequest,
)

from app.services.support_service import (
    get_all_tickets,
    get_ticket,
    get_ticket_messages,
    reply_to_ticket,
    update_ticket_priority,
    update_ticket_status,
)


router = APIRouter(
    prefix="/admin/support",
    tags=["Admin Support"],
)


# ============================================================
# GET ALL TICKETS
# ============================================================

@router.get(
    "/tickets",
    response_model=list[SupportTicketListResponse],
)
def admin_get_tickets(
    status: str | None = Query(
        default=None,
    ),
    category: str | None = Query(
        default=None,
    ),
    priority: str | None = Query(
        default=None,
    ),
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_all_tickets(
        db=db,
        status=status,
        category=category,
        priority=priority,
    )


# ============================================================
# GET SINGLE TICKET
# ============================================================

@router.get(
    "/tickets/{ticket_id}",
    response_model=SupportTicketDetailResponse,
)
def admin_get_ticket(
    ticket_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    ticket = get_ticket(
        db=db,
        ticket_id=ticket_id,
    )

    messages = get_ticket_messages(
        db=db,
        ticket_id=ticket.id,
    )

    return {
        **ticket.__dict__,
        "messages": messages,
    }


# ============================================================
# REPLY
# ============================================================

@router.post(
    "/tickets/{ticket_id}/reply",
    response_model=SupportMessageResponse,
)
def admin_reply(
    ticket_id: int,
    data: SupportTicketReplyRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return reply_to_ticket(
        db=db,
        ticket_id=ticket_id,
        admin_id=current_user.id,
        message=data.message,
    )


# ============================================================
# STATUS
# ============================================================

@router.put(
    "/tickets/{ticket_id}/status",
    response_model=SupportTicketResponse,
)
def admin_update_status(
    ticket_id: int,
    data: SupportTicketStatusRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return update_ticket_status(
        db=db,
        ticket_id=ticket_id,
        status=data.status,
    )


# ============================================================
# PRIORITY
# ============================================================

@router.put(
    "/tickets/{ticket_id}/priority",
    response_model=SupportTicketResponse,
)
def admin_update_priority(
    ticket_id: int,
    data: SupportTicketPriorityRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return update_ticket_priority(
        db=db,
        ticket_id=ticket_id,
        priority=data.priority,
    )
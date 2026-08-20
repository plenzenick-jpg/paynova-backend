from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.support import (
    CreateSupportTicketRequest,
    SupportTicketReplyRequest,
    SupportTicketStatusRequest,
    SupportTicketPriorityRequest,
    SupportTicketResponse,
    SupportMessageResponse,
    SupportTicketDetailResponse,
    SupportTicketListResponse,
)

from app.services.support_service import (
    create_ticket,
    get_user_tickets,
    get_user_ticket,
    get_ticket_messages,
    get_all_tickets,
    get_ticket,
    reply_to_ticket,
    update_ticket_status,
    update_ticket_priority,
)


router = APIRouter(
    prefix="/support",
    tags=["Support"],
)


# ============================================================
# USER SUPPORT
# ============================================================


@router.post(
    "/tickets",
    response_model=SupportTicketResponse,
)
def create_support_ticket(
    data: CreateSupportTicketRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return create_ticket(
        db=db,
        user_id=current_user.id,
        category=data.category,
        subject=data.subject,
        message=data.message,
    )


@router.get(
    "/tickets",
    response_model=list[SupportTicketListResponse],
)
def my_support_tickets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_user_tickets(
        db=db,
        user_id=current_user.id,
    )


@router.get(
    "/tickets/{ticket_id}",
    response_model=SupportTicketDetailResponse,
)
def my_support_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ticket = get_user_ticket(
        db=db,
        user_id=current_user.id,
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
# ADMIN SUPPORT
# ============================================================


def require_admin(
    current_user: User,
):
    if current_user.role not in {
        "OWNER",
        "ADMIN",
    }:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail="Admin access required.",
        )

    return current_user


@router.get(
    "/admin/tickets",
    response_model=list[SupportTicketListResponse],
)
def admin_get_tickets(
    status: str | None = Query(default=None),
    category: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    return get_all_tickets(
        db=db,
        status=status,
        category=category,
        priority=priority,
    )


@router.get(
    "/admin/tickets/{ticket_id}",
    response_model=SupportTicketDetailResponse,
)
def admin_get_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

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


@router.post(
    "/admin/tickets/{ticket_id}/reply",
    response_model=SupportMessageResponse,
)
def admin_reply_ticket(
    ticket_id: int,
    data: SupportTicketReplyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    return reply_to_ticket(
        db=db,
        ticket_id=ticket_id,
        admin_id=current_user.id,
        message=data.message,
    )


@router.put(
    "/admin/tickets/{ticket_id}/status",
    response_model=SupportTicketResponse,
)
def admin_update_ticket_status(
    ticket_id: int,
    data: SupportTicketStatusRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    return update_ticket_status(
        db=db,
        ticket_id=ticket_id,
        status=data.status,
    )


@router.put(
    "/admin/tickets/{ticket_id}/priority",
    response_model=SupportTicketResponse,
)
def admin_update_ticket_priority(
    ticket_id: int,
    data: SupportTicketPriorityRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    return update_ticket_priority(
        db=db,
        ticket_id=ticket_id,
        priority=data.priority,
    )

@router.post(
    "/tickets/{ticket_id}/reply",
    response_model=SupportMessageResponse,
)
def user_reply_ticket(
    ticket_id: int,
    data: SupportTicketReplyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ticket = get_user_ticket(
        db=db,
        user_id=current_user.id,
        ticket_id=ticket_id,
    )

    if ticket.status == "CLOSED":
        from fastapi import HTTPException

        raise HTTPException(
            status_code=409,
            detail="Closed support tickets cannot receive replies.",
        )

    message = data.message.strip()

    if not message:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=400,
            detail="Reply message is required.",
        )

    reply = SupportMessage(
        ticket_id=ticket.id,
        sender_id=current_user.id,
        sender_role="USER",
        message=message,
    )

    db.add(reply)

    if ticket.status == "RESOLVED":
        ticket.status = "OPEN"

    db.commit()
    db.refresh(reply)

    return reply
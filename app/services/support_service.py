from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.support_message import SupportMessage
from app.models.support_ticket import SupportTicket


VALID_CATEGORIES = {
    "General",
    "Deposit",
    "Withdrawal",
    "Investment",
    "Task",
    "Account",
    "Technical",
}

VALID_STATUSES = {
    "OPEN",
    "IN_PROGRESS",
    "RESOLVED",
    "CLOSED",
}

VALID_PRIORITIES = {
    "LOW",
    "NORMAL",
    "HIGH",
    "URGENT",
}


def create_ticket(
    db: Session,
    user_id: int,
    category: str,
    subject: str,
    message: str,
):
    category = category.strip()
    subject = subject.strip()
    message = message.strip()

    if category not in VALID_CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail="Invalid support category.",
        )

    if not subject:
        raise HTTPException(
            status_code=400,
            detail="Support ticket subject is required.",
        )

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Support ticket message is required.",
        )

    ticket = SupportTicket(
        user_id=user_id,
        category=category,
        subject=subject,
        message=message,
        status="OPEN",
        priority="NORMAL",
    )

    db.add(ticket)
    db.flush()

    first_message = SupportMessage(
        ticket_id=ticket.id,
        sender_id=user_id,
        sender_role="USER",
        message=message,
    )

    db.add(first_message)

    db.commit()
    db.refresh(ticket)

    return ticket


def get_user_tickets(
    db: Session,
    user_id: int,
):
    statement = (
        select(SupportTicket)
        .where(
            SupportTicket.user_id == user_id,
        )
        .order_by(
            SupportTicket.updated_at.desc()
        )
    )

    return db.scalars(statement).all()


def get_user_ticket(
    db: Session,
    user_id: int,
    ticket_id: int,
):
    ticket = db.scalar(
        select(SupportTicket).where(
            SupportTicket.id == ticket_id,
            SupportTicket.user_id == user_id,
        )
    )

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Support ticket not found.",
        )

    return ticket


def get_all_tickets(
    db: Session,
    status: str | None = None,
    category: str | None = None,
    priority: str | None = None,
):
    statement = select(SupportTicket)

    if status:
        statement = statement.where(
            SupportTicket.status == status
        )

    if category:
        statement = statement.where(
            SupportTicket.category == category
        )

    if priority:
        statement = statement.where(
            SupportTicket.priority == priority
        )

    statement = statement.order_by(
        SupportTicket.updated_at.desc()
    )

    return db.scalars(statement).all()


def get_ticket(
    db: Session,
    ticket_id: int,
):
    ticket = db.scalar(
        select(SupportTicket).where(
            SupportTicket.id == ticket_id
        )
    )

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Support ticket not found.",
        )

    return ticket


def get_ticket_messages(
    db: Session,
    ticket_id: int,
):
    statement = (
        select(SupportMessage)
        .where(
            SupportMessage.ticket_id == ticket_id
        )
        .order_by(
            SupportMessage.created_at.asc()
        )
    )

    return db.scalars(statement).all()


def reply_to_ticket(
    db: Session,
    ticket_id: int,
    admin_id: int,
    message: str,
):
    message = message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Reply message is required.",
        )

    ticket = get_ticket(
        db=db,
        ticket_id=ticket_id,
    )

    if ticket.status == "CLOSED":
        raise HTTPException(
            status_code=409,
            detail="Closed support tickets cannot receive replies.",
        )

    reply = SupportMessage(
        ticket_id=ticket.id,
        sender_id=admin_id,
        sender_role="ADMIN",
        message=message,
    )

    db.add(reply)

    ticket.assigned_to = admin_id

    if ticket.status == "OPEN":
        ticket.status = "IN_PROGRESS"

    db.commit()
    db.refresh(reply)

    return reply


def update_ticket_status(
    db: Session,
    ticket_id: int,
    status: str,
):
    status = status.strip().upper()

    if status not in VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail="Invalid support ticket status.",
        )

    ticket = get_ticket(
        db=db,
        ticket_id=ticket_id,
    )

    now = datetime.utcnow()

    ticket.status = status

    if status == "RESOLVED":
        ticket.resolved_at = now
        ticket.closed_at = None

    elif status == "CLOSED":
        ticket.closed_at = now

        if ticket.resolved_at is None:
            ticket.resolved_at = now

    else:
        ticket.resolved_at = None
        ticket.closed_at = None

    db.commit()
    db.refresh(ticket)

    return ticket


def update_ticket_priority(
    db: Session,
    ticket_id: int,
    priority: str,
):
    priority = priority.strip().upper()

    if priority not in VALID_PRIORITIES:
        raise HTTPException(
            status_code=400,
            detail="Invalid support ticket priority.",
        )

    ticket = get_ticket(
        db=db,
        ticket_id=ticket_id,
    )

    ticket.priority = priority

    db.commit()
    db.refresh(ticket)

    return ticket
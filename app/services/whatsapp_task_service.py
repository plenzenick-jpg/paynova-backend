from datetime import datetime
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.task_visit import TaskVisit


def create_task_visit(
    db: Session,
    user_id: int,
    claim_id: int,
):
    claim = db.scalar(
        select(TaskClaim).where(
            TaskClaim.id == claim_id,
            TaskClaim.user_id == user_id,
        )
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    if claim.status != "CLAIMED":
        raise HTTPException(
            status_code=400,
            detail="This task cannot be opened.",
        )

    task = db.get(Task, claim.task_id)

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    if task.verification_type != "WHATSAPP_LINK":
        raise HTTPException(
            status_code=400,
            detail="This task is not a WhatsApp link task.",
        )

    existing_visit = db.scalar(
        select(TaskVisit).where(
            TaskVisit.claim_id == claim_id,
        )
    )

    if existing_visit:
        return existing_visit

    token = uuid4().hex

    visit = TaskVisit(
        claim_id=claim.id,
        user_id=user_id,
        task_id=task.id,
        token=token,
    )

    db.add(visit)
    db.commit()
    db.refresh(visit)

    return visit


def record_task_visit(
    db: Session,
    token: str,
):
    visit = db.scalar(
        select(TaskVisit).where(
            TaskVisit.token == token,
        )
    )

    if not visit:
        raise HTTPException(
            status_code=404,
            detail="Task tracking link is invalid.",
        )

    if visit.visited_at is None:
        visit.visited_at = datetime.utcnow()

        db.commit()
        db.refresh(visit)

    return visit


def verify_whatsapp_link_task(
    db: Session,
    user_id: int,
    claim_id: int,
):
    claim = db.scalar(
        select(TaskClaim).where(
            TaskClaim.id == claim_id,
            TaskClaim.user_id == user_id,
        )
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    visit = db.scalar(
        select(TaskVisit).where(
            TaskVisit.claim_id == claim_id,
            TaskVisit.user_id == user_id,
        )
    )

    if not visit:
        raise HTTPException(
            status_code=400,
            detail="Open the WhatsApp task link first.",
        )

    if visit.visited_at is None:
        raise HTTPException(
            status_code=400,
            detail="The WhatsApp task link has not been opened yet.",
        )

    return True
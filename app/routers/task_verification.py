from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.user import User
from app.services.task_verification_service import (
    create_task_verification_token,
)

router = APIRouter(
    prefix="/task-verification",
    tags=["Task Verification"],
)


@router.post("/{task_id}/link")
def create_verification_link(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.is_active == True,
        )
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    # Check whether user already has an active claim
    claim = db.scalar(
        select(TaskClaim).where(
            TaskClaim.user_id == current_user.id,
            TaskClaim.task_id == task.id,
            TaskClaim.status == "CLAIMED",
            TaskClaim.reward_paid == False,
        )
    )

    if not claim:
        claim = TaskClaim(
            user_id=current_user.id,
            task_id=task.id,
            status="CLAIMED",
            reward=task.reward,
        )

        db.add(claim)
        db.flush()

    verification_token = create_task_verification_token(
        db=db,
        user=current_user,
        task=task,
        claim=claim,
    )

    bot_username = "Paynova1_bot"

    verification_link = (
        f"https://t.me/{bot_username}"
        f"?start=task_{verification_token.token}"
    )

    return {
        "message": "Verification link created.",
        "task_id": task.id,
        "claim_id": claim.id,
        "verification_link": verification_link,
        "expires_in_minutes": 10,
    }
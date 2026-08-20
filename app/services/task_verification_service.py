from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.user import User

from app.services.task_verification_token_service import (
    create_task_verification_token,
)


def create_telegram_verification(
    db: Session,
    user_id: int,
    claim_id: int,
):
    # ---------------------------------------------------------
    # GET USER
    # ---------------------------------------------------------

    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    # ---------------------------------------------------------
    # GET CLAIM
    # ---------------------------------------------------------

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

    # ---------------------------------------------------------
    # CHECK CLAIM
    # ---------------------------------------------------------

    if claim.reward_paid:
        raise HTTPException(
            status_code=409,
            detail="This task has already been completed.",
        )

    if claim.status != "CLAIMED":
        raise HTTPException(
            status_code=400,
            detail=(
                f"This task cannot be verified from "
                f"status {claim.status}."
            ),
        )

    # ---------------------------------------------------------
    # GET TASK
    # ---------------------------------------------------------

    task = db.get(Task, claim.task_id)

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    # ---------------------------------------------------------
    # TELEGRAM TASK ONLY
    # ---------------------------------------------------------

    if task.verification_type != "TELEGRAM_MEMBERSHIP":
        raise HTTPException(
            status_code=400,
            detail=(
                "This task does not use Telegram "
                "membership verification."
            ),
        )

    # ---------------------------------------------------------
    # TELEGRAM CONNECTION
    # ---------------------------------------------------------

    if not user.telegram_connected:
        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    "Connect your Telegram account "
                    "before verifying this task."
                ),
                "code": "TELEGRAM_NOT_CONNECTED",
            },
        )

    if not user.telegram_user_id:
        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    "Your Telegram account is not "
                    "properly connected."
                ),
                "code": "TELEGRAM_ID_MISSING",
            },
        )

    # ---------------------------------------------------------
    # TASK CONFIGURATION
    # ---------------------------------------------------------

    if not task.verification_target:
        raise HTTPException(
            status_code=500,
            detail=(
                "This Telegram task has not been "
                "configured correctly."
            ),
        )

    # ---------------------------------------------------------
    # CREATE TOKEN
    # ---------------------------------------------------------

    verification_token = create_task_verification_token(
        db=db,
        user=user,
        task=task,
        claim=claim,
    )

    return {
        "claim_id": claim.id,
        "task_id": task.id,
        "task_title": task.title,
        "reward": claim.reward,
        "token": verification_token.token,
    }

def verify_task(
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

    if claim.reward_paid:
        raise HTTPException(
            status_code=409,
            detail="This task reward has already been paid.",
        )

    if claim.status != "CLAIMED":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Task cannot be completed from "
                f"status {claim.status}."
            ),
        )

    task = db.get(Task, claim.task_id)

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    # Telegram tasks must be verified through Telegram.
    if task.verification_type == "TELEGRAM_MEMBERSHIP":
        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    "This task must be verified through "
                    "Telegram."
                ),
                "code": "TELEGRAM_VERIFICATION_REQUIRED",
            },
        )

    raise HTTPException(
        status_code=400,
        detail=(
            f"Unsupported verification type: "
            f"{task.verification_type}"
        ),
    )
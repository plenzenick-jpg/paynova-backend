from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.user import User
from app.models.task_verification_token import TaskVerificationToken

from app.services.task_verification_token_service import (
    get_verification_token,
    create_task_verification_token,
)

from app.services.telegram_bot_service import (
    verify_telegram_membership,
)

from app.services.wallet_service import (
    credit_task_balance,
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
    # CREATE VERIFICATION TOKEN
    # ---------------------------------------------------------

    verification_token = create_task_verification_token(
        db=db,
        user=user,
        task=task,
        claim=claim,
    )

    # ---------------------------------------------------------
    # RETURN
    # ---------------------------------------------------------

    return {
        "claim_id": claim.id,
        "task_id": task.id,
        "task_title": task.title,
        "reward": claim.reward,
        "token": verification_token.token,
    }

# =============================================================
# GET TELEGRAM TASK VERIFICATION
# =============================================================

def get_telegram_task_verification(
    db: Session,
    token: str,
):
    verification_token = db.scalar(
        select(TaskVerificationToken).where(
            TaskVerificationToken.token == token,
            TaskVerificationToken.used_at.is_(None),
            TaskVerificationToken.expires_at > datetime.utcnow(),
        )
    )

    if not verification_token:
        return None

    user = db.get(
        User,
        verification_token.user_id,
    )

    task = db.get(
        Task,
        verification_token.task_id,
    )

    claim = db.get(
        TaskClaim,
        verification_token.claim_id,
    )

    if not user or not task or not claim:
        return None

    return {
        "user": user,
        "task": task,
        "claim": claim,
        "verification_token": verification_token,
    }


# =============================================================
# VERIFY TELEGRAM TASK
# =============================================================

async def verify_telegram_task(
    db: Session,
    token: str,
):
    # =========================================================
    # LOCK VERIFICATION TOKEN
    # =========================================================

    verification_token = db.scalar(
        select(TaskVerificationToken)
        .where(
            TaskVerificationToken.token == token,
            TaskVerificationToken.used_at.is_(None),
            TaskVerificationToken.expires_at > datetime.utcnow(),
        )
        .with_for_update()
    )

    if not verification_token:
        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    "This verification link is invalid "
                    "or has expired."
                ),
                "code": "INVALID_VERIFICATION_TOKEN",
            },
        )

    # =========================================================
    # GET USER
    # =========================================================

    user = db.get(
        User,
        verification_token.user_id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="PayNova user not found.",
        )

    # =========================================================
    # GET TASK
    # =========================================================

    task = db.get(
        Task,
        verification_token.task_id,
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    # =========================================================
    # LOCK CLAIM
    # =========================================================

    claim = db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.id == verification_token.claim_id,
        )
        .with_for_update()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    # =========================================================
    # SECURITY CHECK
    # =========================================================

    if claim.user_id != user.id:
        raise HTTPException(
            status_code=403,
            detail="This verification token is invalid.",
        )

    # =========================================================
    # CHECK CLAIM
    # =========================================================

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

    # =========================================================
    # CHECK TASK TYPE
    # =========================================================

    if task.verification_type != "TELEGRAM_MEMBERSHIP":
        raise HTTPException(
            status_code=400,
            detail=(
                "This is not a Telegram membership task."
            ),
        )

    # =========================================================
    # CHECK TELEGRAM CONNECTION
    # =========================================================

    if not user.telegram_connected:
        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    "Your Telegram account is not "
                    "connected to PayNova."
                ),
                "code": "TELEGRAM_NOT_CONNECTED",
            },
        )

    if not user.telegram_user_id:
        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    "Your Telegram account does not "
                    "have a Telegram user ID."
                ),
                "code": "TELEGRAM_ID_MISSING",
            },
        )

    # =========================================================
    # CHECK TELEGRAM TARGET
    # =========================================================

    if not task.verification_target:
        raise HTTPException(
            status_code=500,
            detail=(
                "This task has no Telegram "
                "verification target."
            ),
        )

    # =========================================================
    # VERIFY TELEGRAM MEMBERSHIP
    # =========================================================

    try:
        is_member = await verify_telegram_membership(
            telegram_user_id=user.telegram_user_id,
            chat_id=task.verification_target,
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail={
                "message": (
                    "Unable to verify Telegram "
                    "membership right now. "
                    "Please try again."
                ),
                "code": "TELEGRAM_VERIFICATION_FAILED",
            },
        )

    if not is_member:
        raise HTTPException(
            status_code=403,
            detail={
                "message": (
                    "You have not joined the required "
                    "Telegram channel or group."
                ),
                "code": "TELEGRAM_MEMBERSHIP_REQUIRED",
            },
        )

    # =========================================================
    # CREDIT TASK BALANCE
    # =========================================================

    wallet, transaction = credit_task_balance(
        db=db,
        user_id=user.id,
        amount=claim.reward,
        description=(
            f"Reward for completing task "
            f"#{claim.task_id}: {task.title}"
        ),
    )

    # =========================================================
    # COMPLETE CLAIM
    # =========================================================

    now = datetime.utcnow()

    claim.status = "COMPLETED"
    claim.completed_at = now
    claim.verified_at = now
    claim.reward_paid = True

    # =========================================================
    # MARK TOKEN USED
    # =========================================================

    verification_token.used_at = now

    # =========================================================
    # SAVE EVERYTHING TOGETHER
    # =========================================================

    db.commit()

    db.refresh(claim)

    return {
        "success": True,
        "claim_id": claim.id,
        "task_id": task.id,
        "task_title": task.title,
        "reward": claim.reward,
        "reward_paid": True,
        "status": claim.status,
    }
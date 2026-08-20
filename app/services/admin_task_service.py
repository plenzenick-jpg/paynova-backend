from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim

from app.services.wallet_service import (
    credit_task_balance,
)


# ============================================================
# GET PENDING TASK PROOFS
# ============================================================

def get_pending_task_proofs(
    db: Session,
):
    statement = (
        select(TaskClaim)
        .where(
            TaskClaim.status == "SUBMITTED",
        )
        .order_by(
            TaskClaim.proof_submitted_at.asc(),
            TaskClaim.id.asc(),
        )
    )

    return db.scalars(statement).all()


# ============================================================
# GET SINGLE TASK PROOF
# ============================================================

def get_task_proof(
    db: Session,
    claim_id: int,
):
    claim = db.scalar(
        select(TaskClaim).where(
            TaskClaim.id == claim_id,
        )
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    return claim


# ============================================================
# APPROVE TASK PROOF
# ============================================================

def approve_task_proof(
    db: Session,
    claim_id: int,
    admin_id: int,
):
    # --------------------------------------------------------
    # LOCK CLAIM
    # --------------------------------------------------------

    claim = db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.id == claim_id,
        )
        .with_for_update()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    # --------------------------------------------------------
    # CHECK STATUS
    # --------------------------------------------------------

    if claim.status != "SUBMITTED":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "INVALID_PROOF_STATUS",
                "message": (
                    "Only submitted proofs can be approved."
                ),
                "current_status": claim.status,
            },
        )

    # --------------------------------------------------------
    # PREVENT DOUBLE PAYMENT
    # --------------------------------------------------------

    if claim.reward_paid:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "REWARD_ALREADY_PAID",
                "message": (
                    "The reward for this task has already "
                    "been paid."
                ),
            },
        )

    # --------------------------------------------------------
    # GET TASK
    # --------------------------------------------------------

    task = db.scalar(
        select(Task)
        .where(
            Task.id == claim.task_id,
        )
        .with_for_update()
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    # --------------------------------------------------------
    # CHECK COMPLETION LIMIT
    # --------------------------------------------------------

    if (
        task.max_completions is not None
        and task.completion_count >= task.max_completions
    ):
        raise HTTPException(
            status_code=409,
            detail={
                "code": "TASK_COMPLETION_LIMIT_REACHED",
                "message": (
                    "This task has already reached its "
                    "maximum number of completions."
                ),
            },
        )

    # --------------------------------------------------------
    # CREDIT TASK BALANCE
    # --------------------------------------------------------

    try:
        wallet, transaction = credit_task_balance(
            db=db,
            user_id=claim.user_id,
            amount=claim.reward,
            description=(
                f"Reward for completing task #{task.id}"
            ),
        )

        # ----------------------------------------------------
        # UPDATE CLAIM
        # ----------------------------------------------------

        now = datetime.utcnow()

        claim.status = "APPROVED"
        claim.reward_paid = True

        claim.completed_at = now
        claim.verified_at = now

        claim.reviewed_by = admin_id
        claim.reviewed_at = now

        claim.rejection_reason = None

        # ----------------------------------------------------
        # UPDATE TASK
        # ----------------------------------------------------

        task.completion_count += 1

        # ----------------------------------------------------
        # COMMIT
        # ----------------------------------------------------

        db.commit()

        db.refresh(claim)

        return claim

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


# ============================================================
# REJECT TASK PROOF
# ============================================================

def reject_task_proof(
    db: Session,
    claim_id: int,
    admin_id: int,
    reason: str,
):
    # --------------------------------------------------------
    # VALIDATE REASON
    # --------------------------------------------------------

    reason = reason.strip()

    if not reason:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "REJECTION_REASON_REQUIRED",
                "message": (
                    "A rejection reason is required."
                ),
            },
        )

    if len(reason) > 2000:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "REJECTION_REASON_TOO_LONG",
                "message": (
                    "Rejection reason cannot exceed "
                    "2000 characters."
                ),
            },
        )

    # --------------------------------------------------------
    # LOCK CLAIM
    # --------------------------------------------------------

    claim = db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.id == claim_id,
        )
        .with_for_update()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    # --------------------------------------------------------
    # CHECK STATUS
    # --------------------------------------------------------

    if claim.status != "SUBMITTED":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "INVALID_PROOF_STATUS",
                "message": (
                    "Only submitted proofs can be rejected."
                ),
                "current_status": claim.status,
            },
        )

    # --------------------------------------------------------
    # UPDATE CLAIM
    # --------------------------------------------------------

    now = datetime.utcnow()

    claim.status = "REJECTED"
    claim.reward_paid = False

    claim.reviewed_by = admin_id
    claim.reviewed_at = now

    claim.rejection_reason = reason

    # --------------------------------------------------------
    # COMMIT
    # --------------------------------------------------------

    db.commit()

    db.refresh(claim)

    return claim
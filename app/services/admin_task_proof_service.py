from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.task_proof import TaskProof

from app.services.notification_service import create_notification
from app.services.wallet_service import credit_task_balance


# ============================================================
# GET PENDING PROOFS
# ============================================================


def get_pending_task_proofs(
    db: Session,
):
    statement = (
        select(TaskProof)
        .where(
            TaskProof.status == "PENDING",
        )
        .order_by(
            TaskProof.created_at.asc()
        )
    )

    return db.scalars(statement).all()


# ============================================================
# GET SINGLE PROOF
# ============================================================


def get_task_proof(
    db: Session,
    proof_id: int,
):
    proof = db.scalar(
        select(TaskProof)
        .where(
            TaskProof.id == proof_id,
        )
    )

    if not proof:
        raise HTTPException(
            status_code=404,
            detail="Task proof not found.",
        )

    return proof


# ============================================================
# APPROVE PROOF
# ============================================================


def approve_task_proof(
    db: Session,
    proof_id: int,
    admin_id: int,
):
    proof = db.scalar(
        select(TaskProof)
        .where(
            TaskProof.id == proof_id,
        )
        .with_for_update()
    )

    if not proof:
        raise HTTPException(
            status_code=404,
            detail="Task proof not found.",
        )

    # --------------------------------------------------------
    # PREVENT DOUBLE REVIEW
    # --------------------------------------------------------

    if proof.status != "PENDING":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "PROOF_ALREADY_REVIEWED",
                "message": (
                    "This proof has already been reviewed."
                ),
                "current_status": proof.status,
            },
        )

    # --------------------------------------------------------
    # LOCK CLAIM
    # --------------------------------------------------------

    claim = db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.id == proof.claim_id,
        )
        .with_for_update()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    # --------------------------------------------------------
    # PREVENT DOUBLE PAYMENT
    # --------------------------------------------------------

    if claim.reward_paid:
        raise HTTPException(
            status_code=409,
            detail="This task reward has already been paid.",
        )

    if claim.status != "SUBMITTED":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "INVALID_CLAIM_STATUS",
                "message": (
                    "This claim is not awaiting proof review."
                ),
                "current_status": claim.status,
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
    # PAY REWARD
    # --------------------------------------------------------

    wallet, transaction = credit_task_balance(
        db=db,
        user_id=claim.user_id,
        amount=Decimal(str(claim.reward)),
        description=(
            f"Reward for completing task #{task.id}"
        ),
    )

    # --------------------------------------------------------
    # REVIEW TIMESTAMP
    # --------------------------------------------------------

    now = datetime.utcnow()

    # --------------------------------------------------------
    # UPDATE PROOF
    # --------------------------------------------------------

    proof.status = "APPROVED"
    proof.reviewed_by = admin_id
    proof.reviewed_at = now
    proof.rejection_reason = None

    # --------------------------------------------------------
    # UPDATE CLAIM
    # --------------------------------------------------------

    claim.status = "COMPLETED"
    claim.reward_paid = True
    claim.completed_at = now
    claim.verified_at = now
    claim.reviewed_by = admin_id
    claim.reviewed_at = now
    claim.rejection_reason = None

    # --------------------------------------------------------
    # UPDATE TASK
    # --------------------------------------------------------

    task.completion_count += 1

    # --------------------------------------------------------
    # NOTIFICATION
    # --------------------------------------------------------

    create_notification(
        db=db,
        user_id=claim.user_id,
        notification_type="TASK_APPROVED",
        title="Task Approved",
        message=(
            f"Your proof for task #{task.id} was approved. "
            f"₦{claim.reward:,.2f} has been added to your "
            "Task Balance."
        ),
        reference_type="TASK_CLAIM",
        reference_id=claim.id,
    )

    # --------------------------------------------------------
    # COMMIT
    # --------------------------------------------------------

    db.commit()

    db.refresh(proof)
    db.refresh(claim)

    return proof, claim, wallet, transaction


# ============================================================
# REJECT PROOF
# ============================================================


def reject_task_proof(
    db: Session,
    proof_id: int,
    admin_id: int,
    reason: str,
):
    reason = reason.strip()

    if not reason:
        raise HTTPException(
            status_code=400,
            detail="A rejection reason is required.",
        )

    if len(reason) > 2000:
        raise HTTPException(
            status_code=400,
            detail=(
                "Rejection reason cannot exceed "
                "2000 characters."
            ),
        )

    # --------------------------------------------------------
    # LOCK PROOF
    # --------------------------------------------------------

    proof = db.scalar(
        select(TaskProof)
        .where(
            TaskProof.id == proof_id,
        )
        .with_for_update()
    )

    if not proof:
        raise HTTPException(
            status_code=404,
            detail="Task proof not found.",
        )

    # --------------------------------------------------------
    # PREVENT DOUBLE REVIEW
    # --------------------------------------------------------

    if proof.status != "PENDING":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "PROOF_ALREADY_REVIEWED",
                "message": (
                    "This proof has already been reviewed."
                ),
                "current_status": proof.status,
            },
        )

    # --------------------------------------------------------
    # LOCK CLAIM
    # --------------------------------------------------------

    claim = db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.id == proof.claim_id,
        )
        .with_for_update()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    # --------------------------------------------------------
    # PREVENT REJECTION AFTER PAYMENT
    # --------------------------------------------------------

    if claim.reward_paid:
        raise HTTPException(
            status_code=409,
            detail=(
                "This task has already been paid "
                "and cannot be rejected."
            ),
        )

    if claim.status != "SUBMITTED":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "INVALID_CLAIM_STATUS",
                "message": (
                    "This claim is not awaiting review."
                ),
                "current_status": claim.status,
            },
        )

    # --------------------------------------------------------
    # REVIEW
    # --------------------------------------------------------

    now = datetime.utcnow()

    proof.status = "REJECTED"
    proof.reviewed_by = admin_id
    proof.reviewed_at = now
    proof.rejection_reason = reason

    claim.status = "REJECTED"
    claim.reward_paid = False
    claim.reviewed_by = admin_id
    claim.reviewed_at = now
    claim.rejection_reason = reason

    # --------------------------------------------------------
    # NOTIFICATION
    # --------------------------------------------------------

    create_notification(
        db=db,
        user_id=claim.user_id,
        notification_type="TASK_REJECTED",
        title="Task Proof Rejected",
        message=(
            f"Your proof for task #{claim.task_id} "
            f"was rejected. Reason: {reason}"
        ),
        reference_type="TASK_CLAIM",
        reference_id=claim.id,
    )

    # --------------------------------------------------------
    # COMMIT
    # --------------------------------------------------------

    db.commit()

    db.refresh(proof)
    db.refresh(claim)

    return proof, claim
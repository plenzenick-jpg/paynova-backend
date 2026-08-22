from datetime import datetime

from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.task_proof import TaskProof

from app.services.file_storage_service import (
    save_task_proof_file,
)
from app.core.config import settings

from app.models.user import User

from app.services.email_service import (
    send_admin_task_submission_alert,
)

from app.services.notification_service import (
    create_notification,
)


async def submit_task_proof(
    db: Session,
    user_id: int,
    claim_id: int,
    file: UploadFile,
    note: str | None = None,
):
    # =========================================================
    # GET CLAIM
    # =========================================================

    claim = db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.id == claim_id,
            TaskClaim.user_id == user_id,
        )
        .with_for_update()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    # =========================================================
    # CLAIM STATUS
    # =========================================================

    if claim.status != "CLAIMED":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "INVALID_CLAIM_STATUS",
                "message": (
                    "Proof can only be submitted "
                    "for an active task claim."
                ),
                "current_status": claim.status,
            },
        )

    # =========================================================
    # CLAIM EXPIRATION
    # =========================================================

    now = datetime.utcnow()

    if (
        claim.expires_at is not None
        and now > claim.expires_at
    ):
        claim.status = "EXPIRED"

        db.commit()

        raise HTTPException(
            status_code=409,
            detail={
                "code": "CLAIM_EXPIRED",
                "message": (
                    "This task claim has expired."
                ),
            },
        )

    # =========================================================
    # GET TASK
    # =========================================================

    task = db.scalar(
        select(Task).where(
            Task.id == claim.task_id,
        )
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    # =========================================================
    # CHECK PROOF REQUIREMENT
    # =========================================================

    if not task.proof_required:
        raise HTTPException(
            status_code=400,
            detail=(
                "This task does not require "
                "proof submission."
            ),
        )

    # =========================================================
    # PREVENT DUPLICATE PROOF
    # =========================================================

    existing_proof = db.scalar(
        select(TaskProof)
        .where(
            TaskProof.claim_id == claim.id,
        )
    )

    if existing_proof:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "PROOF_ALREADY_SUBMITTED",
                "message": (
                    "Proof has already been submitted "
                    "for this task."
                ),
            },
        )

    # =========================================================
    # SAVE FILE
    # =========================================================

    uploaded = await save_task_proof_file(
        file=file,
        user_id=user_id,
        claim_id=claim.id,
    )

    # =========================================================
    # CREATE PROOF
    # =========================================================

    proof = TaskProof(
        claim_id=claim.id,
        user_id=user_id,
        task_id=task.id,
        proof_type=uploaded["proof_type"],
        file_url=uploaded["file_url"],
        file_name=uploaded["file_name"],
        mime_type=uploaded["mime_type"],
        file_size=uploaded["file_size"],
        note=(
            note.strip()
            if note and note.strip()
            else None
        ),
        status="PENDING",
        created_at=now,
        updated_at=now,
    )

    db.add(proof)


    claim.proof_file_url = proof_file_url.strip()
    claim.proof_type = normalized_type
    claim.proof_note = (
        proof_note.strip()
        if proof_note
        else None
    )

    # =========================================================
    # UPDATE CLAIM
    # =========================================================

    claim.status = "SUBMITTED"
    claim.proof_submitted_at = now

    # =========================================================
    # NOTIFICATION
    # =========================================================

    create_notification(
        db=db,
        user_id=user_id,
        notification_type="TASK_PROOF_SUBMITTED",
        title="Proof Submitted",
        message=(
            f"Your proof for task #{claim.task_id} "
            "has been submitted and is awaiting review."
        ),
        reference_type="TASK_CLAIM",
        reference_id=claim.id,
    )

    # =========================================================
    # COMMIT
    # =========================================================

    db.commit()

    db.refresh(proof)
    db.refresh(claim)

        # =========================================================
    # ADMIN EMAIL ALERT
    # =========================================================

    user = db.scalar(
        select(User).where(
            User.id == user_id,
        )
    )

    if user and user.email:
        try:
            send_admin_task_submission_alert(
                user_id=user.id,
                user_email=user.email,
                task_id=task.id,
                task_title=task.title,
                reward=task.reward,
                submission_id=proof.id,
                submitted_at=proof.created_at,
                review_url=(
                    f"{settings.frontend_url}"
                    f"/admin/task-submissions/{proof.id}"
                ),
            )
        except Exception:
            # Email failure must never undo a successful
            # task-proof submission.
            pass

    # =========================================================
    # RETURN BOTH PROOF + CLAIM
    # =========================================================

    return {
        "message": (
            "Your proof has been submitted "
            "successfully and is awaiting review."
        ),
        "proof": proof,
        "claim": claim,
    }
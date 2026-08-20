from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.user import User
from app.services.task_access_service import has_task_access
from app.services.wallet_service import credit_task_balance


NIGERIA_TIMEZONE = ZoneInfo("Africa/Lagos")
UTC = ZoneInfo("UTC")

MAX_DAILY_TASKS = 3

ACTIVE_CLAIM_STATUSES = (
    "CLAIMED",
    "SUBMITTED",
)

# ============================================================
# TIME HELPERS
# ============================================================


def utc_now() -> datetime:
    """
    Return the current UTC time as a naive datetime.

    The database currently uses naive DateTime columns,
    so all values stored in the database remain UTC-naive.
    """
    return datetime.now(UTC).replace(tzinfo=None)


def get_nigeria_day_range():
    """
    Return the beginning and end of the current Nigerian day
    converted to naive UTC datetimes.
    """

    nigeria_now = datetime.now(NIGERIA_TIMEZONE)

    nigeria_today = nigeria_now.date()

    start_of_day_nigeria = datetime(
        nigeria_today.year,
        nigeria_today.month,
        nigeria_today.day,
        0,
        0,
        0,
        tzinfo=NIGERIA_TIMEZONE,
    )

    start_of_next_day_nigeria = (
        start_of_day_nigeria + timedelta(days=1)
    )

    start_utc = (
        start_of_day_nigeria
        .astimezone(UTC)
        .replace(tzinfo=None)
    )

    end_utc = (
        start_of_next_day_nigeria
        .astimezone(UTC)
        .replace(tzinfo=None)
    )

    return start_utc, end_utc


# ============================================================
# DAILY TASK LIMIT
# ============================================================


def get_daily_task_count(
    db: Session,
    user_id: int,
) -> int:
    """
    Count successfully completed and paid tasks
    during the current Nigerian calendar day.
    """

    start_utc, end_utc = get_nigeria_day_range()

    count = db.scalar(
        select(func.count(TaskClaim.id))
        .where(
            TaskClaim.user_id == user_id,
            TaskClaim.status == "COMPLETED",
            TaskClaim.reward_paid.is_(True),
            TaskClaim.completed_at >= start_utc,
            TaskClaim.completed_at < end_utc,
        )
    )

    return int(count or 0)


# ============================================================
# ACTIVE CLAIM CHECK
# ============================================================


def get_active_claim(
    db: Session,
    user_id: int,
    task_id: int,
):
    """
    Find an active claim for a user/task combination.
    """

    return db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.user_id == user_id,
            TaskClaim.task_id == task_id,
            TaskClaim.status.in_(
                ACTIVE_CLAIM_STATUSES
            ),
        )
        .order_by(
            TaskClaim.id.desc()
        )
    )


# ============================================================
# EXPIRED CLAIM HANDLING
# ============================================================


def expire_claim_if_needed(
    db: Session,
    claim: TaskClaim,
) -> bool:
    """
    Mark a claim as expired if its expiry time has passed.

    Returns True when the claim was changed to EXPIRED.
    """

    if not claim.expires_at:
        return False

    if (
        claim.status in ACTIVE_CLAIM_STATUSES
        and claim.expires_at <= utc_now()
    ):
        claim.status = "EXPIRED"

        db.flush()

        return True

    return False


# ============================================================
# CLAIM TASK
# ============================================================


def claim_task(
    db: Session,
    user_id: int,
    task_id: int,
):
    """
    Create a new task claim.
    """

    # --------------------------------------------------------
    # MARKETPLACE ACCESS
    # --------------------------------------------------------

    if not has_task_access(
        db=db,
        user_id=user_id,
    ):
        raise HTTPException(
            status_code=403,
            detail={
                "message": (
                    "Pay a minimum of ₦750 "
                    "to access available tasks."
                ),
                "minimum_price": 750,
            },
        )

    # --------------------------------------------------------
    # USER
    # --------------------------------------------------------

    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive.",
        )

    # --------------------------------------------------------
    # TASK
    # --------------------------------------------------------

    task = db.scalar(
        select(Task)
        .where(
            Task.id == task_id,
            Task.is_active.is_(True),
        )
        .with_for_update()
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found or inactive.",
        )

    # --------------------------------------------------------
    # MAX COMPLETIONS
    # --------------------------------------------------------

    if (
        task.max_completions is not None
        and task.completion_count
        >= task.max_completions
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "This task has reached its "
                "maximum number of completions."
            ),
        )

    # --------------------------------------------------------
    # DAILY LIMIT
    # --------------------------------------------------------

    daily_count = get_daily_task_count(
        db=db,
        user_id=user_id,
    )

    if daily_count >= MAX_DAILY_TASKS:
        raise HTTPException(
            status_code=429,
            detail={
                "message": (
                    "You have completed your maximum "
                    "of 3 tasks for today. "
                    "Come back tomorrow."
                ),
                "daily_limit": MAX_DAILY_TASKS,
                "completed_today": daily_count,
            },
        )

    # --------------------------------------------------------
    # ACTIVE CLAIM
    # --------------------------------------------------------

    existing_claim = get_active_claim(
        db=db,
        user_id=user_id,
        task_id=task_id,
    )

    if existing_claim:

        # If an old claim has expired, allow a new claim.
        if expire_claim_if_needed(
            db=db,
            claim=existing_claim,
        ):
            db.flush()

        else:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": (
                        "You already have an active "
                        "claim for this task."
                    ),
                    "claim_id": existing_claim.id,
                    "status": existing_claim.status,
                    "expires_at": (
                        existing_claim.expires_at
                    ),
                },
            )

    # --------------------------------------------------------
    # REPEAT RULE
    # --------------------------------------------------------

    if not task.allow_repeat:

        previous_claim = db.scalar(
            select(TaskClaim)
            .where(
                TaskClaim.user_id == user_id,
                TaskClaim.task_id == task_id,
            )
            .order_by(
                TaskClaim.id.desc()
            )
        )

        if previous_claim:
            raise HTTPException(
                status_code=409,
                detail=(
                    "You have already completed or "
                    "claimed this task."
                ),
            )

    # --------------------------------------------------------
    # CLAIM EXPIRATION
    # --------------------------------------------------------

    now = utc_now()

    duration = max(
        task.claim_duration_minutes,
        1,
    )

    expires_at = (
        now + timedelta(minutes=duration)
    )

    # --------------------------------------------------------
    # CREATE CLAIM
    # --------------------------------------------------------

    claim = TaskClaim(
        user_id=user_id,
        task_id=task.id,
        status="CLAIMED",
        reward=task.reward,
        reward_paid=False,
        claimed_at=now,
        expires_at=expires_at,
    )

    db.add(claim)

    db.commit()
    db.refresh(claim)

    return claim


# ============================================================
# SUBMIT PROOF
# ============================================================


def submit_task_proof(
    db: Session,
    user_id: int,
    claim_id: int,
    proof_file_url: str,
    proof_type: str,
    proof_note: str | None = None,
):
    """
    Submit proof for a proof-required task.

    The reward is NOT paid here.

    The claim moves:

        CLAIMED -> SUBMITTED
    """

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

    # --------------------------------------------------------
    # EXPIRE CLAIM
    # --------------------------------------------------------

    if expire_claim_if_needed(
        db=db,
        claim=claim,
    ):
        db.commit()

        raise HTTPException(
            status_code=410,
            detail="This task claim has expired.",
        )

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    if claim.status != "CLAIMED":
        raise HTTPException(
            status_code=409,
            detail=(
                f"Proof cannot be submitted while "
                f"the claim is {claim.status}."
            ),
        )

    # --------------------------------------------------------
    # TASK
    # --------------------------------------------------------

    task = db.get(Task, claim.task_id)

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    if not task.proof_required:
        raise HTTPException(
            status_code=400,
            detail=(
                "This task does not require "
                "proof submission."
            ),
        )

    # --------------------------------------------------------
    # VALIDATE PROOF
    # --------------------------------------------------------

    if not proof_file_url.strip():
        raise HTTPException(
            status_code=400,
            detail="Proof file is required.",
        )

    allowed_types = {
        "SCREENSHOT",
        "IMAGE",
        "VIDEO",
        "LINK",
        "TEXT",
    }

    normalized_type = proof_type.upper().strip()

    if normalized_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Invalid proof type.",
        )

    # --------------------------------------------------------
    # SAVE PROOF
    # --------------------------------------------------------

    claim.proof_file_url = (
        proof_file_url.strip()
    )

    claim.proof_type = normalized_type

    claim.proof_note = (
        proof_note.strip()
        if proof_note
        else None
    )

    claim.proof_submitted_at = utc_now()

    claim.status = "SUBMITTED"

    db.commit()
    db.refresh(claim)

    return claim


# ============================================================
# COMPLETE AUTOMATIC TASK
# ============================================================


def complete_task(
    db: Session,
    user_id: int,
    claim_id: int,
):
    """
    Complete tasks that use automatic verification.

    Proof-required tasks must go through the admin
    review workflow instead.
    """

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

    # --------------------------------------------------------
    # PREVENT DOUBLE PAYMENT
    # --------------------------------------------------------

    if claim.reward_paid:
        raise HTTPException(
            status_code=409,
            detail="This task reward has already been paid.",
        )

    # --------------------------------------------------------
    # EXPIRE
    # --------------------------------------------------------

    if expire_claim_if_needed(
        db=db,
        claim=claim,
    ):
        db.commit()

        raise HTTPException(
            status_code=410,
            detail="This task claim has expired.",
        )

    # --------------------------------------------------------
    # TASK
    # --------------------------------------------------------

    task = db.scalar(
        select(Task)
        .where(Task.id == claim.task_id)
        .with_for_update()
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task associated with this claim was not found.",
        )

    # --------------------------------------------------------
    # PROOF TASKS
    # --------------------------------------------------------

    if task.proof_required:
        raise HTTPException(
            status_code=400,
            detail=(
                "This task requires proof submission "
                "and admin review."
            ),
        )

    # --------------------------------------------------------
    # TELEGRAM VERIFICATION
    # --------------------------------------------------------

    if task.verification_type == "TELEGRAM_MEMBERSHIP":

        from app.services.telegram_bot_service import (
            verify_telegram_membership,
        )

        user = db.get(User, user_id)

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        if not user.telegram_connected:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": (
                        "Connect your Telegram account "
                        "before completing this task."
                    ),
                    "code": "TELEGRAM_NOT_CONNECTED",
                },
            )

        if not user.telegram_user_id:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": (
                        "Your Telegram account is "
                        "not properly connected."
                    ),
                    "code": "TELEGRAM_ID_MISSING",
                },
            )

        if not task.verification_target:
            raise HTTPException(
                status_code=500,
                detail=(
                    "This Telegram task has not been "
                    "configured with a verification target."
                ),
            )

        chat_id = task.verification_target

        try:
            try:
                chat_id = int(chat_id)
            except (ValueError, TypeError):
                pass

            import asyncio

            try:
                asyncio.get_running_loop()

                raise HTTPException(
                    status_code=500,
                    detail=(
                        "Telegram verification must be "
                        "handled asynchronously."
                    ),
                )

            except RuntimeError:
                is_member = asyncio.run(
                    verify_telegram_membership(
                        telegram_user_id=user.telegram_user_id,
                        chat_id=chat_id,
                    )
                )

        except HTTPException:
            raise

        except Exception:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Unable to verify Telegram membership "
                    "right now. Please try again."
                ),
            )

        if not is_member:
            raise HTTPException(
                status_code=403,
                detail={
                    "message": (
                        "You have not joined the required "
                        "Telegram channel or group."
                    ),
                    "code": (
                        "TELEGRAM_MEMBERSHIP_REQUIRED"
                    ),
                },
            )

    else:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported automatic verification "
                f"type: {task.verification_type}"
            ),
        )

    # --------------------------------------------------------
    # COMPLETE CLAIM
    # --------------------------------------------------------

    now = utc_now()

    claim.status = "COMPLETED"
    claim.completed_at = now
    claim.verified_at = now

    # --------------------------------------------------------
    # PAY REWARD
    # --------------------------------------------------------

    credit_task_balance(
        db=db,
        user_id=user_id,
        amount=Decimal(str(claim.reward)),
        description=(
            f"Reward for completing task #{claim.task_id}"
        ),
    )

    claim.reward_paid = True

    # --------------------------------------------------------
    # UPDATE COMPLETION COUNT
    # --------------------------------------------------------

    task.completion_count += 1

    db.commit()
    db.refresh(claim)

    return claim


# ============================================================
# APPROVE PROOF
# ============================================================


def approve_task_claim(
    db: Session,
    reviewer_id: int,
    claim_id: int,
):
    """
    Approve a submitted proof and pay the task reward.
    """

    claim = db.scalar(
        select(TaskClaim)
        .where(TaskClaim.id == claim_id)
        .with_for_update()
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

    if claim.status != "SUBMITTED":
        raise HTTPException(
            status_code=409,
            detail=(
                f"Only submitted claims can be approved. "
                f"Current status: {claim.status}."
            ),
        )

    task = db.scalar(
        select(Task)
        .where(Task.id == claim.task_id)
        .with_for_update()
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    now = utc_now()

    claim.status = "COMPLETED"
    claim.reward_paid = False
    claim.verified_at = now
    claim.completed_at = now
    claim.reviewed_by = reviewer_id
    claim.reviewed_at = now
    claim.rejection_reason = None

    # --------------------------------------------------------
    # PAY REWARD
    # --------------------------------------------------------

    credit_task_balance(
        db=db,
        user_id=claim.user_id,
        amount=Decimal(str(claim.reward)),
        description=(
            f"Reward for completing task #{claim.task_id}"
        ),
    )

    claim.reward_paid = True

    task.completion_count += 1

    db.commit()
    db.refresh(claim)

    return claim


# ============================================================
# REJECT PROOF
# ============================================================


def reject_task_claim(
    db: Session,
    reviewer_id: int,
    claim_id: int,
    rejection_reason: str,
):
    """
    Reject submitted proof.

    The reward is not paid.
    """

    claim = db.scalar(
        select(TaskClaim)
        .where(TaskClaim.id == claim_id)
        .with_for_update()
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    if claim.status != "SUBMITTED":
        raise HTTPException(
            status_code=409,
            detail=(
                f"Only submitted claims can be rejected. "
                f"Current status: {claim.status}."
            ),
        )

    reason = rejection_reason.strip()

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

    now = utc_now()

    claim.status = "REJECTED"
    claim.reward_paid = False
    claim.reviewed_by = reviewer_id
    claim.reviewed_at = now
    claim.rejection_reason = reason

    db.commit()
    db.refresh(claim)

    return claim


# ============================================================
# GET CLAIM
# ============================================================


def get_task_claim(
    db: Session,
    user_id: int,
    claim_id: int,
):
    """
    Return a user's claim.
    """

    claim = db.scalar(
        select(TaskClaim)
        .where(
            TaskClaim.id == claim_id,
            TaskClaim.user_id == user_id,
        )
    )

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Task claim not found.",
        )

    # Automatically mark an expired active claim.
    if expire_claim_if_needed(
        db=db,
        claim=claim,
    ):
        db.commit()
        db.refresh(claim)

    return claim


# ============================================================
# TASK CLAIM HISTORY
# ============================================================


def get_task_claim_history(
    db: Session,
    user_id: int,
):
    """
    Return the user's task claim history.
    """

    rows = db.execute(
        select(
            TaskClaim,
            Task.title,
        )
        .join(
            Task,
            Task.id == TaskClaim.task_id,
        )
        .where(
            TaskClaim.user_id == user_id,
        )
        .order_by(
            TaskClaim.created_at.desc()
        )
    ).all()

    items = []

    for claim, task_title in rows:

        if expire_claim_if_needed(
            db=db,
            claim=claim,
        ):
            db.flush()

        items.append(
            {
                "claim_id": claim.id,
                "task_id": claim.task_id,
                "task_title": task_title,
                "status": claim.status,
                "reward": claim.reward,
                "reward_paid": claim.reward_paid,
                "claimed_at": claim.claimed_at,
                "expires_at": claim.expires_at,
                "proof_submitted_at": (
                    claim.proof_submitted_at
                ),
                "completed_at": claim.completed_at,
                "verified_at": claim.verified_at,
                "reviewed_at": claim.reviewed_at,
                "rejection_reason": (
                    claim.rejection_reason
                ),
            }
        )

    db.commit()

    return {
        "items": items,
        "total": len(items),
    }
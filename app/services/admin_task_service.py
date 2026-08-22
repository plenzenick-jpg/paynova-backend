from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task

from app.schemas.admin_task import (
    AdminTaskCreateRequest,
    AdminTaskUpdateRequest,
)


# ============================================================
# VALIDATE TASK VALUES
# ============================================================

def validate_task_values(
    access_price: Decimal,
    reward: Decimal,
    verification_type: str,
    proof_required: bool,
):
    if access_price < Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task access price cannot be negative.",
        )

    if reward <= Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task reward must be greater than zero.",
        )

    verification_type = (
        verification_type or ""
    ).strip().upper()

    if not verification_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification type is required.",
        )

    if (
        proof_required
        and verification_type == "NONE"
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Proof cannot be required when "
                "verification type is NONE."
            ),
        )


# ============================================================
# GET ALL TASKS
# ============================================================

def get_all_admin_tasks(
    db: Session,
):
    statement = (
        select(Task)
        .order_by(
            Task.created_at.desc()
        )
    )

    return db.scalars(statement).all()


# ============================================================
# GET SINGLE TASK
# ============================================================

def get_admin_task(
    db: Session,
    task_id: int,
):
    task = db.scalar(
        select(Task).where(
            Task.id == task_id
        )
    )

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found.",
        )

    return task


# ============================================================
# CREATE TASK
# ============================================================

def create_admin_task(
    db: Session,
    data: AdminTaskCreateRequest,
):
    access_price = Decimal(
        str(data.access_price)
    )

    reward = Decimal(
        str(data.reward)
    )

    verification_type = (
        data.verification_type
        .strip()
        .upper()
    )

    validate_task_values(
        access_price=access_price,
        reward=reward,
        verification_type=verification_type,
        proof_required=data.proof_required,
    )

    task = Task(
        title=data.title.strip(),
        description=data.description.strip(),
        category=data.category.strip(),
        tier=data.tier.strip(),

        access_price=access_price,
        reward=reward,

        verification_type=verification_type,
        proof_required=data.proof_required,

        proof_instructions=(
            data.proof_instructions.strip()
            if data.proof_instructions
            else None
        ),

        verification_target=(
            data.verification_target.strip()
            if data.verification_target
            else None
        ),

        task_url=(
            data.task_url.strip()
            if data.task_url
            else None
        ),

        instructions=(
            data.instructions.strip()
            if data.instructions
            else None
        ),

        is_active=data.is_active,

        max_completions=data.max_completions,

        claim_duration_minutes=(
            data.claim_duration_minutes
        ),

        allow_repeat=data.allow_repeat,

        completion_count=0,
    )

    db.add(task)

    try:
        db.commit()
        db.refresh(task)

    except Exception:
        db.rollback()
        raise

    return task


# ============================================================
# UPDATE TASK
# ============================================================

def update_admin_task(
    db: Session,
    task_id: int,
    data: AdminTaskUpdateRequest,
):
    task = get_admin_task(
        db=db,
        task_id=task_id,
    )

    update_data = data.model_dump(
        exclude_unset=True,
    )

    final_access_price = Decimal(
        str(
            update_data.get(
                "access_price",
                task.access_price,
            )
        )
    )

    final_reward = Decimal(
        str(
            update_data.get(
                "reward",
                task.reward,
            )
        )
    )

    final_verification_type = (
        update_data.get(
            "verification_type",
            task.verification_type,
        )
        .strip()
        .upper()
    )

    final_proof_required = update_data.get(
        "proof_required",
        task.proof_required,
    )

    validate_task_values(
        access_price=final_access_price,
        reward=final_reward,
        verification_type=final_verification_type,
        proof_required=final_proof_required,
    )

    # --------------------------------------------------------
    # BASIC INFORMATION
    # --------------------------------------------------------

    if "title" in update_data:
        task.title = update_data["title"].strip()

    if "description" in update_data:
        task.description = (
            update_data["description"].strip()
        )

    if "category" in update_data:
        task.category = (
            update_data["category"].strip()
        )

    if "tier" in update_data:
        task.tier = (
            update_data["tier"].strip()
        )

    # --------------------------------------------------------
    # PRICING
    # --------------------------------------------------------

    if "access_price" in update_data:
        task.access_price = final_access_price

    if "reward" in update_data:
        task.reward = final_reward

    # --------------------------------------------------------
    # VERIFICATION
    # --------------------------------------------------------

    if "verification_type" in update_data:
        task.verification_type = (
            final_verification_type
        )

    if "proof_required" in update_data:
        task.proof_required = (
            final_proof_required
        )

    if "proof_instructions" in update_data:
        value = update_data[
            "proof_instructions"
        ]

        task.proof_instructions = (
            value.strip()
            if value
            else None
        )

    if "verification_target" in update_data:
        value = update_data[
            "verification_target"
        ]

        task.verification_target = (
            value.strip()
            if value
            else None
        )

    # --------------------------------------------------------
    # TASK INFORMATION
    # --------------------------------------------------------

    if "task_url" in update_data:
        value = update_data["task_url"]

        task.task_url = (
            value.strip()
            if value
            else None
        )

    if "instructions" in update_data:
        value = update_data["instructions"]

        task.instructions = (
            value.strip()
            if value
            else None
        )

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    if "is_active" in update_data:
        task.is_active = update_data[
            "is_active"
        ]

    # --------------------------------------------------------
    # AVAILABILITY
    # --------------------------------------------------------

    if "max_completions" in update_data:
        task.max_completions = update_data[
            "max_completions"
        ]

    if "claim_duration_minutes" in update_data:
        task.claim_duration_minutes = update_data[
            "claim_duration_minutes"
        ]

    if "allow_repeat" in update_data:
        task.allow_repeat = update_data[
            "allow_repeat"
        ]

    try:
        db.commit()
        db.refresh(task)

    except Exception:
        db.rollback()
        raise

    return task


# ============================================================
# ACTIVATE / DEACTIVATE TASK
# ============================================================

def set_admin_task_status(
    db: Session,
    task_id: int,
    is_active: bool,
):
    task = get_admin_task(
        db=db,
        task_id=task_id,
    )

    task.is_active = is_active

    try:
        db.commit()
        db.refresh(task)

    except Exception:
        db.rollback()
        raise

    return task
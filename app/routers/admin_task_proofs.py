from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.admin_task_proof import (
    AdminTaskProofResponse,
    TaskProofRejectRequest,
    TaskProofReviewResponse,
)

from app.services.admin_task_proof_service import (
    approve_task_proof,
    get_pending_task_proofs,
    get_task_proof,
    reject_task_proof,
)


router = APIRouter(
    prefix="/admin/tasks/proofs",
    tags=["Admin - Task Proofs"],
)


# ============================================================
# ADMIN CHECK
# ============================================================

def require_admin(
    current_user: User,
):
    if current_user.role not in {
        "ADMIN",
        "SUPER_ADMIN",
        "OWNER",
    }:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail="Administrator access required.",
        )

    return current_user


# ============================================================
# GET PENDING PROOFS
# ============================================================

@router.get(
    "/pending",
    response_model=list[AdminTaskProofResponse],
)
def pending_proofs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    return get_pending_task_proofs(
        db=db,
    )


# ============================================================
# GET SINGLE PROOF
# ============================================================

@router.get(
    "/{proof_id}",
    response_model=AdminTaskProofResponse,
)
def single_proof(
    proof_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    return get_task_proof(
        db=db,
        proof_id=proof_id,
    )


# ============================================================
# APPROVE
# ============================================================

@router.post(
    "/{proof_id}/approve",
    response_model=TaskProofReviewResponse,
)
def approve_proof(
    proof_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    proof, claim, wallet, transaction = (
        approve_task_proof(
            db=db,
            proof_id=proof_id,
            admin_id=current_user.id,
        )
    )

    return {
        "message": (
            "Task proof approved and reward credited."
        ),
        "proof": proof,
    }


# ============================================================
# REJECT
# ============================================================

@router.post(
    "/{proof_id}/reject",
    response_model=TaskProofReviewResponse,
)
def reject_proof(
    proof_id: int,
    data: TaskProofRejectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_admin(current_user)

    proof, claim = reject_task_proof(
        db=db,
        proof_id=proof_id,
        admin_id=current_user.id,
        reason=data.reason,
    )

    return {
        "message": (
            "Task proof rejected successfully."
        ),
        "proof": proof,
    }
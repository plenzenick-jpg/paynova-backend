from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.admin_task import (
    AdminTaskClaimResponse,
    RejectTaskProofRequest,
)

from app.services.admin_task_service import (
    get_pending_task_proofs,
    get_task_proof,
    approve_task_proof,
    reject_task_proof,
)


router = APIRouter(
    prefix="/admin/tasks",
    tags=["Admin Tasks"],
)


# ============================================================
# PENDING PROOFS
# ============================================================

@router.get(
    "/proofs/pending",
    response_model=list[AdminTaskClaimResponse],
)
def get_pending_proofs(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_pending_task_proofs(
        db=db,
    )


# ============================================================
# SINGLE PROOF
# ============================================================

@router.get(
    "/proofs/{claim_id}",
    response_model=AdminTaskClaimResponse,
)
def get_proof(
    claim_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_task_proof(
        db=db,
        claim_id=claim_id,
    )


# ============================================================
# APPROVE
# ============================================================

@router.post(
    "/proofs/{claim_id}/approve",
    response_model=AdminTaskClaimResponse,
)
def approve_proof(
    claim_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return approve_task_proof(
        db=db,
        claim_id=claim_id,
        admin_id=current_user.id,
    )


# ============================================================
# REJECT
# ============================================================

@router.post(
    "/proofs/{claim_id}/reject",
    response_model=AdminTaskClaimResponse,
)
def reject_proof(
    claim_id: int,
    data: RejectTaskProofRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return reject_task_proof(
        db=db,
        claim_id=claim_id,
        admin_id=current_user.id,
        reason=data.reason,
    )
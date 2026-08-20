from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.admin_withdrawal import (
    AdminWithdrawalResponse,
    WithdrawalRejectRequest,
)

from app.services.admin_withdrawal_service import (
    get_pending_withdrawals,
    approve_withdrawal,
    reject_withdrawal,
    complete_withdrawal,
)


router = APIRouter(
    prefix="/admin/withdrawals",
    tags=["Admin Withdrawals"],
)


# ============================================================
# PENDING WITHDRAWALS
# ============================================================

@router.get(
    "/pending",
    response_model=list[AdminWithdrawalResponse],
)
def pending_withdrawals(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_pending_withdrawals(
        db=db,
    )


# ============================================================
# APPROVE WITHDRAWAL
# ============================================================

@router.post(
    "/{withdrawal_id}/approve",
    response_model=AdminWithdrawalResponse,
)
def approve_withdrawal_endpoint(
    withdrawal_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return approve_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=current_user.id,
    )


# ============================================================
# REJECT WITHDRAWAL
# ============================================================

@router.post(
    "/{withdrawal_id}/reject",
    response_model=AdminWithdrawalResponse,
)
def reject_withdrawal_endpoint(
    withdrawal_id: int,
    data: WithdrawalRejectRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return reject_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=current_user.id,
        reason=data.reason,
    )


# ============================================================
# COMPLETE WITHDRAWAL
# ============================================================

@router.post(
    "/{withdrawal_id}/complete",
    response_model=AdminWithdrawalResponse,
)
def complete_withdrawal_endpoint(
    withdrawal_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return complete_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=current_user.id,
    )
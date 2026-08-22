from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.admin_wallet import (
    AdminDepositApproveRequest,
    AdminDepositRejectRequest,
    AdminDepositResponse,
    AdminWithdrawalRejectRequest,
    AdminWithdrawalResponse,
)

from app.services.admin_wallet_service import (
    admin_approve_withdrawal,
    admin_complete_withdrawal,
    admin_reject_withdrawal,
    approve_deposit,
    get_admin_deposit,
    get_admin_deposits,
    get_admin_withdrawal,
    get_admin_withdrawals,
    reject_deposit,
)


router = APIRouter(
    prefix="/admin/wallet",
    tags=["Admin Wallet"],
)


# ============================================================
# DEPOSITS
# ============================================================

@router.get(
    "/deposits",
    response_model=list[AdminDepositResponse],
)
def admin_get_deposits(
    status_filter: str | None = Query(
        default=None,
        alias="status",
    ),
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_deposits(
        db=db,
        status_filter=status_filter,
    )


# ============================================================
# SINGLE DEPOSIT
# ============================================================

@router.get(
    "/deposits/{deposit_id}",
    response_model=AdminDepositResponse,
)
def admin_get_deposit(
    deposit_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_deposit(
        db=db,
        deposit_id=deposit_id,
    )


# ============================================================
# APPROVE DEPOSIT
# ============================================================

@router.patch(
    "/deposits/{deposit_id}/approve",
    response_model=AdminDepositResponse,
)
def admin_approve_deposit(
    deposit_id: int,
    data: AdminDepositApproveRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return approve_deposit(
        db=db,
        deposit_id=deposit_id,
        admin_user_id=current_user.id,
        admin_note=data.admin_note,
    )


# ============================================================
# REJECT DEPOSIT
# ============================================================

@router.patch(
    "/deposits/{deposit_id}/reject",
    response_model=AdminDepositResponse,
)
def admin_reject_deposit(
    deposit_id: int,
    data: AdminDepositRejectRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return reject_deposit(
        db=db,
        deposit_id=deposit_id,
        admin_user_id=current_user.id,
        reason=data.reason,
    )


# ============================================================
# WITHDRAWALS
# ============================================================

@router.get(
    "/withdrawals",
    response_model=list[AdminWithdrawalResponse],
)
def admin_get_withdrawals_endpoint(
    status_filter: str | None = Query(
        default=None,
        alias="status",
    ),
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_withdrawals(
        db=db,
        status_filter=status_filter,
    )


# ============================================================
# SINGLE WITHDRAWAL
# ============================================================

@router.get(
    "/withdrawals/{withdrawal_id}",
    response_model=AdminWithdrawalResponse,
)
def admin_get_withdrawal_endpoint(
    withdrawal_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
    )


# ============================================================
# APPROVE WITHDRAWAL
# ============================================================

@router.patch(
    "/withdrawals/{withdrawal_id}/approve",
    response_model=AdminWithdrawalResponse,
)
def admin_approve_withdrawal_endpoint(
    withdrawal_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return admin_approve_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=current_user.id,
    )


# ============================================================
# REJECT WITHDRAWAL
# ============================================================

@router.patch(
    "/withdrawals/{withdrawal_id}/reject",
    response_model=AdminWithdrawalResponse,
)
def admin_reject_withdrawal_endpoint(
    withdrawal_id: int,
    data: AdminWithdrawalRejectRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return admin_reject_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=current_user.id,
        reason=data.reason,
    )


# ============================================================
# COMPLETE WITHDRAWAL
# ============================================================

@router.patch(
    "/withdrawals/{withdrawal_id}/complete",
    response_model=AdminWithdrawalResponse,
)
def admin_complete_withdrawal_endpoint(
    withdrawal_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return admin_complete_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=current_user.id,
    )
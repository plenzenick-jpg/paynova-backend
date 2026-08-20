from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.admin_wallet import (
    AdminWalletAdjustmentRequest,
    AdminWalletResponse,
)

from app.services.admin_wallet_service import (
    get_admin_user_wallet,
    admin_credit_wallet,
    admin_debit_wallet,
)


router = APIRouter(
    prefix="/admin/wallets",
    tags=["Admin Wallets"],
)


# ============================================================
# GET USER WALLET
# ============================================================

@router.get(
    "/{user_id}",
    response_model=AdminWalletResponse,
)
def get_wallet(
    user_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_user_wallet(
        db=db,
        user_id=user_id,
    )


# ============================================================
# CREDIT
# ============================================================

@router.post(
    "/{user_id}/credit",
    response_model=AdminWalletResponse,
)
def credit_wallet(
    user_id: int,
    data: AdminWalletAdjustmentRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    wallet, transaction = admin_credit_wallet(
        db=db,
        user_id=user_id,
        amount=data.amount,
        balance_type=data.balance_type,
        reason=data.reason,
        admin_user_id=current_user.id,
    )

    return wallet


# ============================================================
# DEBIT
# ============================================================

@router.post(
    "/{user_id}/debit",
    response_model=AdminWalletResponse,
)
def debit_wallet(
    user_id: int,
    data: AdminWalletAdjustmentRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    wallet, transaction = admin_debit_wallet(
        db=db,
        user_id=user_id,
        amount=data.amount,
        balance_type=data.balance_type,
        reason=data.reason,
        admin_user_id=current_user.id,
    )

    return wallet
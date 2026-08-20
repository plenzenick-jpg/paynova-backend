from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.withdrawal import (
    WithdrawalAccountResponse,
    WithdrawalCreateRequest,
    WithdrawalResponse,
)

from app.services.withdrawal_service import (
    create_withdrawal,
    get_user_withdrawals,
    get_user_withdrawal,
    get_withdrawal_account,
)


router = APIRouter(
    prefix="/withdrawals",
    tags=["Withdrawals"],
)


# ============================================================
# CREATE WITHDRAWAL
# ============================================================

@router.post(
    "/",
    response_model=WithdrawalResponse,
)
def create_withdrawal_endpoint(
    data: WithdrawalCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return create_withdrawal(
        db=db,
        user_id=current_user.id,
        amount=data.amount,
        balance_type=data.balance_type.value,
    )


# ============================================================
# MY WITHDRAWALS
# ============================================================

@router.get(
    "/",
    response_model=list[WithdrawalResponse],
)
def get_my_withdrawals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_user_withdrawals(
        db=db,
        user_id=current_user.id,
    )


# ============================================================
# MY WITHDRAWAL ACCOUNT
# ============================================================

@router.get(
    "/account",
    response_model=WithdrawalAccountResponse | None,
)
def get_my_withdrawal_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_withdrawal_account(
        db=db,
        user_id=current_user.id,
    )


# ============================================================
# SINGLE WITHDRAWAL
# ============================================================

@router.get(
    "/{withdrawal_id}",
    response_model=WithdrawalResponse,
)
def get_my_withdrawal(
    withdrawal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_user_withdrawal(
        db=db,
        user_id=current_user.id,
        withdrawal_id=withdrawal_id,
    )
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.withdrawal_account import (
    WithdrawalAccountCreate,
    WithdrawalAccountUpdate,
    WithdrawalAccountResponse,
)

from app.services.withdrawal_account_service import (
    get_withdrawal_account,
    create_withdrawal_account,
    update_withdrawal_account,
    disable_withdrawal_account,
)


router = APIRouter(
    prefix="/withdrawal-account",
    tags=["Withdrawal Account"],
)


# ============================================================
# GET MY WITHDRAWAL ACCOUNT
# ============================================================

@router.get(
    "/",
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
# CREATE WITHDRAWAL ACCOUNT
# ============================================================

@router.post(
    "/",
    response_model=WithdrawalAccountResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_my_withdrawal_account(
    data: WithdrawalAccountCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return create_withdrawal_account(
        db=db,
        user_id=current_user.id,
        data=data,
    )


# ============================================================
# UPDATE WITHDRAWAL ACCOUNT
# ============================================================

@router.put(
    "/",
    response_model=WithdrawalAccountResponse,
)
def update_my_withdrawal_account(
    data: WithdrawalAccountUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return update_withdrawal_account(
        db=db,
        user_id=current_user.id,
        data=data,
    )


# ============================================================
# DISABLE WITHDRAWAL ACCOUNT
# ============================================================

@router.delete(
    "/",
)
def disable_my_withdrawal_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return disable_withdrawal_account(
        db=db,
        user_id=current_user.id,
    )
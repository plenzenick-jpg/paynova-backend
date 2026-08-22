from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.deposit_account import (
    DepositAccountResponse,
    DepositAccountUpdateRequest,
)

from app.services.deposit_account_service import (
    get_deposit_account,
    update_deposit_account,
)


router = APIRouter(
    prefix="/admin/deposit-account",
    tags=["Admin - Deposit Account"],
)


@router.get(
    "",
    response_model=DepositAccountResponse,
)
def get_admin_deposit_account(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    account = get_deposit_account(db)

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Deposit account has not been configured.",
        )

    return account


@router.put(
    "",
    response_model=DepositAccountResponse,
)
def update_admin_deposit_account(
    data: DepositAccountUpdateRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return update_deposit_account(
        db=db,
        data=data,
    )
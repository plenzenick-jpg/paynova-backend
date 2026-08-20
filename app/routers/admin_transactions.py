from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.admin_transaction import (
    AdminTransactionResponse,
)

from app.services.admin_transaction_service import (
    get_admin_transactions,
    get_admin_transaction,
)


router = APIRouter(
    prefix="/admin/transactions",
    tags=["Admin Transactions"],
)


# ============================================================
# ALL TRANSACTIONS
# ============================================================

@router.get(
    "",
    response_model=list[AdminTransactionResponse],
)
def list_transactions(
    transaction_type: str | None = None,
    status: str | None = None,
    user_id: int | None = None,
    search: str | None = None,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_transactions(
        db=db,
        transaction_type=transaction_type,
        status=status,
        user_id=user_id,
        search=search,
    )


# ============================================================
# SINGLE TRANSACTION
# ============================================================

@router.get(
    "/{transaction_id}",
    response_model=AdminTransactionResponse,
)
def transaction_details(
    transaction_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    transaction = get_admin_transaction(
        db=db,
        transaction_id=transaction_id,
    )

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found.",
        )

    return transaction
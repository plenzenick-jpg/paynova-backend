from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.transaction import Transaction
from app.models.user import User

from app.schemas.transaction import TransactionResponse


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


@router.get(
    "/",
    response_model=list[TransactionResponse],
)
def get_my_transactions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(Transaction)
        .where(
            Transaction.user_id == current_user.id
        )
        .order_by(
            Transaction.created_at.desc()
        )
    )

    return db.scalars(statement).all()


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse,
)
def get_my_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    transaction = db.scalar(
        select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == current_user.id,
        )
    )

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found.",
        )

    return transaction
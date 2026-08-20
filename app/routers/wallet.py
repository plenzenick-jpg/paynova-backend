from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.wallet import Wallet
from app.schemas.wallet import WalletResponse

from app.schemas.wallet import WalletDashboardResponse

from app.services.wallet_service import (
    get_wallet_dashboard,
)


router = APIRouter(
    prefix="/wallet",
    tags=["Wallet"],
)


@router.get(
    "/",
    response_model=WalletResponse,
)
def get_wallet(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = select(Wallet).where(
        Wallet.user_id == current_user.id
    )

    wallet = db.scalar(statement)

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found.",
        )

    return wallet

@router.get(
    "/dashboard",
    response_model=WalletDashboardResponse,
)
def wallet_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_wallet_dashboard(
        db=db,
        user_id=current_user.id,
    )

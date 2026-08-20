from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User
from app.models.deposit import Deposit

from app.schemas.deposit import (
    DepositResponse,
    DepositReviewRequest,
)

from app.services.deposit_service import (
    get_deposit_for_admin,
    approve_deposit,
    reject_deposit,
)


router = APIRouter(
    prefix="/admin/deposits",
    tags=["Admin Deposits"],
)


# ============================================================
# LIST PENDING DEPOSITS
# ============================================================

@router.get(
    "/pending",
    response_model=list[DepositResponse],
)
def get_pending_deposits(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    statement = (
        select(Deposit)
        .where(
            Deposit.status == "PAYMENT_CONFIRMED"
        )
        .order_by(
            Deposit.created_at.asc()
        )
    )

    return db.scalars(statement).all()


# ============================================================
# GET DEPOSIT
# ============================================================

@router.get(
    "/{deposit_id}",
    response_model=DepositResponse,
)
def get_admin_deposit(
    deposit_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_deposit_for_admin(
        db=db,
        deposit_id=deposit_id,
    )


# ============================================================
# APPROVE DEPOSIT
# ============================================================

@router.post(
    "/{deposit_id}/approve",
    response_model=DepositResponse,
)
def approve_admin_deposit(
    deposit_id: int,
    data: DepositReviewRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return approve_deposit(
        db=db,
        deposit_id=deposit_id,
        admin_id=current_user.id,
        admin_note=data.admin_note,
    )


# ============================================================
# REJECT DEPOSIT
# ============================================================

@router.post(
    "/{deposit_id}/reject",
    response_model=DepositResponse,
)
def reject_admin_deposit(
    deposit_id: int,
    data: DepositReviewRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return reject_deposit(
        db=db,
        deposit_id=deposit_id,
        admin_id=current_user.id,
        admin_note=data.admin_note,
    )
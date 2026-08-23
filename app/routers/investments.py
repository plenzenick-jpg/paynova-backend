from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.investment import (
    InvestmentResponse,
    InvestmentCreateRequest,
)

from app.schemas.investment_payout import (
    InvestmentPayoutResponse,
)

from app.services.investment_service import (
    start_investment,
    get_my_investments,
    get_my_investment,
    get_investment_payouts,
    process_due_investments,
)


router = APIRouter(
    prefix="/investments",
    tags=["Investments"],
)


# --------------------------------------------------------------------------
# START INVESTMENT
# --------------------------------------------------------------------------


@router.post(
    "/{plan_id}/start",
    response_model=InvestmentResponse,
)
def start_investment_endpoint(
    plan_id: int,
    data: InvestmentCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return start_investment(
        db=db,
        user_id=current_user.id,
        plan_id=plan_id,
        amount=data.amount,
    )


# --------------------------------------------------------------------------
# LIST MY INVESTMENTS
# --------------------------------------------------------------------------


@router.get(
    "/",
    response_model=list[InvestmentResponse],
)
def list_my_investments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_my_investments(
        db=db,
        user_id=current_user.id,
    )


# --------------------------------------------------------------------------
# GET SINGLE INVESTMENT
# --------------------------------------------------------------------------


@router.get(
    "/{investment_id}",
    response_model=InvestmentResponse,
)
def get_my_investment_endpoint(
    investment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_my_investment(
        db=db,
        user_id=current_user.id,
        investment_id=investment_id,
    )


# --------------------------------------------------------------------------
# GET INVESTMENT PAYOUTS
# --------------------------------------------------------------------------


@router.get(
    "/{investment_id}/payouts",
    response_model=list[InvestmentPayoutResponse],
)
def get_investment_payout_history(
    investment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_investment_payouts(
        db=db,
        user_id=current_user.id,
        investment_id=investment_id,
    )


# --------------------------------------------------------------------------
# PROCESS DUE INVESTMENTS
# --------------------------------------------------------------------------


@router.post(
    "/process-due",
)
def process_due_investments_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Process investment payouts that are currently due.

    This endpoint is restricted to administrators.
    It is intended as a temporary/manual processing mechanism
    until automatic scheduled processing is connected.
    """

    user_role = str(
        getattr(current_user, "role", "")
    ).upper()

    if user_role not in {"ADMIN", "SUPER_ADMIN"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )

    return process_due_investments(
        db=db,
    )
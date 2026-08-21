from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.investment import InvestmentResponse, InvestmentCreateRequest
from app.schemas.investment_payout import InvestmentPayoutResponse
from app.services.investment_service import (
    start_investment,
    get_my_investments,
    get_my_investment,
    get_investment_payouts,
)


router = APIRouter(
    prefix="/investments",
    tags=["Investments"],
)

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
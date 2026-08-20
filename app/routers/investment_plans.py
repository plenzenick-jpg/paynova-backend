from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.investment_plan import (
    InvestmentPlanResponse,
)

from app.services.investment_plan_service import (
    get_active_investment_plans,
)


router = APIRouter(
    prefix="/investment-plans",
    tags=["Investment Plans"],
)


@router.get(
    "/",
    response_model=list[InvestmentPlanResponse],
)
def list_investment_plans(
    db: Session = Depends(get_db),
):
    return get_active_investment_plans(
        db=db,
    )
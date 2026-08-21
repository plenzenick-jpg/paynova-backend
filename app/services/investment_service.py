from datetime import datetime, timedelta
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import Investment
from app.models.investment_plan import InvestmentPlan
from app.models.transaction import Transaction
from app.models.wallet import Wallet
from app.services.wallet_service import create_transaction_reference
from app.models.investment_payout import InvestmentPayout


def get_investment_plan(
    db: Session,
    plan_id: int,
) -> InvestmentPlan:
    plan = db.scalar(
        select(InvestmentPlan).where(
            InvestmentPlan.id == plan_id,
            InvestmentPlan.is_active.is_(True),
        )
    )

    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Investment plan not found or inactive.",
        )

    return plan


def start_investment(
    db: Session,
    user_id: int,
    plan_id: int,
) -> Investment:
    # ---------------------------------------------------------
    # GET ACTIVE PLAN
    # ---------------------------------------------------------

    plan = get_investment_plan(
        db=db,
        plan_id=plan_id,
    )

    investment_amount = Decimal(str(amount))

    minimum_amount = Decimal(
        str(plan.minimum_amount)
    )

    maximum_amount = (
        Decimal(str(plan.maximum_amount))
        if plan.maximum_amount is not None
        else None
    )

    if investment_amount < minimum_amount:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVESTMENT_BELOW_MINIMUM",
                "message": (
                    f"Minimum investment amount is "
                    f"₦{minimum_amount:,.2f}."
                ),
                "minimum_amount": str(minimum_amount),
            },
        )

    if (
        maximum_amount is not None
        and investment_amount > maximum_amount
    ):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVESTMENT_ABOVE_MAXIMUM",
                "message": (
                    f"Maximum investment amount is "
                    f"₦{maximum_amount:,.2f}."
                ),
                "maximum_amount": str(maximum_amount),
            },
        )

    daily_profit = Decimal(
        str(plan.daily_profit)
    )

    # ---------------------------------------------------------
    # LOCK USER WALLET
    # ---------------------------------------------------------

    wallet = db.scalar(
        select(Wallet)
        .where(Wallet.user_id == user_id)
        .with_for_update()
    )

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found.",
        )

    main_balance = Decimal(
        str(wallet.main_balance or 0)
    )

    # ---------------------------------------------------------
    # CHECK BALANCE
    # ---------------------------------------------------------

    if main_balance < investment_amount:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Insufficient main wallet balance.",
                "required": float(investment_amount),
                "available": float(main_balance),
            },
        )

    existing_active = db.scalar(
        select(Investment).where(
            Investment.user_id == user_id,
            Investment.status == "ACTIVE",
        )
   )

    if existing_active:
        raise HTTPException(
            status_code=400,
            detail="You already have an active investment.",
        )
    # ---------------------------------------------------------
    # DEDUCT INVESTMENT FROM MAIN WALLET
    # ---------------------------------------------------------

    balance_before = main_balance
    balance_after = main_balance - investment_amount

    wallet.main_balance = balance_after
    wallet.available_balance = balance_after

    # ---------------------------------------------------------
    # START INVESTMENT CYCLE
    # ---------------------------------------------------------

    now = datetime.utcnow()

    next_payout_at = now + timedelta(days=1)

    ends_at = now + timedelta(days=plan.cycle_days)
    investment = Investment(
        user_id=user_id,
        plan_id=plan.id,
        amount=investment_amount,
        daily_profit=daily_profit,
        cycle_days=plan.cycle_days,
        days_completed=0,
        total_profit=Decimal("0.00"),
        status="ACTIVE",
        started_at=now,
        next_payout_at=next_payout_at,
        completed_at=None,
        ends_at=ends_at,
    )

    db.add(investment)

    # Flush so Investment.id is available
    # for the transaction description.
    db.flush()

    # ---------------------------------------------------------
    # RECORD INVESTMENT TRANSACTION
    # ---------------------------------------------------------

    transaction = Transaction(
        user_id=user_id,
        transaction_type="INVESTMENT",
        amount=investment_amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=(
            f"Investment started in {plan.name} plan "
            f"(Investment #{investment.id})"
        ),
    )

    db.add(transaction)

    # ---------------------------------------------------------
    # SAVE EVERYTHING
    # ---------------------------------------------------------

    db.commit()
    db.refresh(investment)

    return investment

def get_my_investments(
    db: Session,
    user_id: int,
):
    statement = (
        select(Investment)
        .where(
            Investment.user_id == user_id
        )
        .order_by(
            Investment.created_at.desc()
        )
    )

    return db.scalars(statement).all()


def get_my_investment(
    db: Session,
    user_id: int,
    investment_id: int,
):
    investment = db.scalar(
        select(Investment).where(
            Investment.id == investment_id,
            Investment.user_id == user_id,
        )
    )

    if not investment:
        raise HTTPException(
            status_code=404,
            detail="Investment not found.",
        )

    return investment


def get_investment_payouts(
    db: Session,
    user_id: int,
    investment_id: int,
):
    # Make sure this investment belongs to the user
    investment = db.scalar(
        select(Investment).where(
            Investment.id == investment_id,
            Investment.user_id == user_id,
        )
    )

    if not investment:
        raise HTTPException(
            status_code=404,
            detail="Investment not found.",
        )

    statement = (
        select(InvestmentPayout)
        .where(
            InvestmentPayout.investment_id
            == investment_id,
            InvestmentPayout.user_id
            == user_id,
        )
        .order_by(
            InvestmentPayout.day_number.asc()
        )
    )

    return db.scalars(statement).all()
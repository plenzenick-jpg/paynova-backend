from datetime import datetime, timedelta
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import Investment
from app.models.investment_plan import InvestmentPlan
from app.models.investment_payout import InvestmentPayout
from app.models.transaction import Transaction
from app.models.wallet import Wallet
from app.services.wallet_service import create_transaction_reference


# ============================================================================
# HELPERS
# ============================================================================


def calculate_available_balance(
    wallet: Wallet,
) -> Decimal:
    """
    Calculate the user's total currently available balance.
    """

    return (
        Decimal(str(wallet.main_balance or 0))
        + Decimal(str(wallet.task_balance or 0))
        + Decimal(str(wallet.investment_balance or 0))
    )


# ============================================================================
# INVESTMENT PLAN
# ============================================================================


def get_investment_plan(
    db: Session,
    plan_id: int,
) -> InvestmentPlan:
    """
    Get an active investment plan.
    """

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


# ============================================================================
# START INVESTMENT
# ============================================================================


def start_investment(
    db: Session,
    user_id: int,
    plan_id: int,
    amount: Decimal,
) -> Investment:
    """
    Start a new investment.

    Rules:
    - Plan must be active.
    - Amount must be within plan limits.
    - User must have enough main wallet balance.
    - User can only have one ACTIVE investment.
    - Investment principal is deducted from main_balance.
    """

    # ------------------------------------------------------------------------
    # GET PLAN
    # ------------------------------------------------------------------------

    plan = get_investment_plan(
        db=db,
        plan_id=plan_id,
    )

    investment_amount = Decimal(
        str(amount)
    )

    minimum_amount = Decimal(
        str(plan.minimum_amount)
    )

    maximum_amount = (
        Decimal(str(plan.maximum_amount))
        if plan.maximum_amount is not None
        else None
    )

    # ------------------------------------------------------------------------
    # VALIDATE AMOUNT
    # ------------------------------------------------------------------------

    if investment_amount <= 0:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_INVESTMENT_AMOUNT",
                "message": (
                    "Investment amount must be greater than zero."
                ),
            },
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
                "minimum_amount": str(
                    minimum_amount
                ),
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
                "maximum_amount": str(
                    maximum_amount
                ),
            },
        )

    daily_profit = Decimal(
        str(plan.daily_profit)
    )

    # ------------------------------------------------------------------------
    # LOCK WALLET
    # ------------------------------------------------------------------------

    wallet = db.scalar(
        select(Wallet)
        .where(
            Wallet.user_id == user_id
        )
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

    # ------------------------------------------------------------------------
    # CHECK BALANCE
    # ------------------------------------------------------------------------

    if main_balance < investment_amount:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INSUFFICIENT_BALANCE",
                "message": (
                    "Insufficient main wallet balance."
                ),
                "required": str(
                    investment_amount
                ),
                "available": str(
                    main_balance
                ),
            },
        )

    # ------------------------------------------------------------------------
    # ONLY ONE ACTIVE INVESTMENT
    # ------------------------------------------------------------------------

    existing_active = db.scalar(
        select(Investment).where(
            Investment.user_id == user_id,
            Investment.status == "ACTIVE",
        )
    )

    if existing_active:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "ACTIVE_INVESTMENT_EXISTS",
                "message": (
                    "You already have an active investment."
                ),
                "investment_id": existing_active.id,
            },
        )

    # ------------------------------------------------------------------------
    # DEDUCT PRINCIPAL
    # ------------------------------------------------------------------------

    balance_before = main_balance

    balance_after = (
        main_balance - investment_amount
    )

    wallet.main_balance = balance_after

    wallet.available_balance = (
        calculate_available_balance(wallet)
    )

    # ------------------------------------------------------------------------
    # CREATE INVESTMENT
    # ------------------------------------------------------------------------

    now = datetime.utcnow()

    next_payout_at = (
        now + timedelta(days=1)
    )

    ends_at = (
        now + timedelta(
            days=plan.cycle_days
        )
    )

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

    db.flush()

    # ------------------------------------------------------------------------
    # CREATE INVESTMENT TRANSACTION
    # ------------------------------------------------------------------------

    transaction = Transaction(
        user_id=user_id,
        transaction_type="INVESTMENT",
        amount=investment_amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=(
            f"Investment started in "
            f"{plan.name} plan "
            f"(Investment #{investment.id})"
        ),
    )

    db.add(transaction)

    # ------------------------------------------------------------------------
    # SAVE
    # ------------------------------------------------------------------------

    db.commit()

    db.refresh(investment)

    return investment


# ============================================================================
# PROCESS ONE INVESTMENT
# ============================================================================


def process_investment_payout(
    db: Session,
    investment: Investment,
    now: datetime | None = None,
) -> bool:
    """
    Process all investment payout days currently due.

    Returns True if at least one payout was processed.
    """

    if now is None:
        now = datetime.utcnow()

    if investment.status != "ACTIVE":
        return False

    processed = False

    # ------------------------------------------------------------------------
    # PROCESS EVERY MISSED/DUE PAYOUT
    # ------------------------------------------------------------------------

    while (
        investment.days_completed
        < investment.cycle_days
        and investment.next_payout_at <= now
    ):
        current_day = (
            investment.days_completed + 1
        )

        # --------------------------------------------------------------------
        # DUPLICATE PROTECTION
        # --------------------------------------------------------------------

        existing_payout = db.scalar(
            select(InvestmentPayout).where(
                InvestmentPayout.investment_id
                == investment.id,
                InvestmentPayout.day_number
                == current_day,
            )
        )

        if existing_payout:
            investment.days_completed = (
                current_day
            )

            if (
                current_day
                >= investment.cycle_days
            ):
                investment.status = "COMPLETED"

                if investment.completed_at is None:
                    investment.completed_at = now

                investment.next_payout_at = now

            else:
                investment.next_payout_at = (
                    investment.started_at
                    + timedelta(
                        days=current_day + 1
                    )
                )

            continue

        # --------------------------------------------------------------------
        # LOCK USER WALLET
        # --------------------------------------------------------------------

        wallet = db.scalar(
            select(Wallet)
            .where(
                Wallet.user_id
                == investment.user_id
            )
            .with_for_update()
        )

        if not wallet:
            raise HTTPException(
                status_code=404,
                detail=(
                    f"Wallet not found for user "
                    f"{investment.user_id}."
                ),
            )

        # --------------------------------------------------------------------
        # CALCULATE PROFIT
        # --------------------------------------------------------------------

        payout_amount = Decimal(
            str(investment.daily_profit)
        )

        balance_before = Decimal(
            str(
                wallet.investment_balance
                or 0
            )
        )

        balance_after = (
            balance_before
            + payout_amount
        )

        # --------------------------------------------------------------------
        # CREDIT INVESTMENT BALANCE
        # --------------------------------------------------------------------

        wallet.investment_balance = (
            balance_after
        )

        wallet.available_balance = (
            calculate_available_balance(wallet)
        )

        # --------------------------------------------------------------------
        # CREATE PAYOUT RECORD
        # --------------------------------------------------------------------

        payout = InvestmentPayout(
            investment_id=investment.id,
            user_id=investment.user_id,
            day_number=current_day,
            amount=payout_amount,
            status="PAID",
            paid_at=now,
        )

        db.add(payout)

        # --------------------------------------------------------------------
        # CREATE TRANSACTION
        # --------------------------------------------------------------------

        transaction = Transaction(
            user_id=investment.user_id,
            transaction_type="INVESTMENT_PROFIT",
            amount=payout_amount,
            balance_before=balance_before,
            balance_after=balance_after,
            status="COMPLETED",
            reference=create_transaction_reference(),
            description=(
                f"Investment #{investment.id} "
                f"daily profit — "
                f"Day {current_day}/"
                f"{investment.cycle_days}"
            ),
        )

        db.add(transaction)

        # --------------------------------------------------------------------
        # UPDATE INVESTMENT
        # --------------------------------------------------------------------

        investment.days_completed = (
            current_day
        )

        investment.total_profit = (
            Decimal(
                str(
                    investment.total_profit
                    or 0
                )
            )
            + payout_amount
        )

        processed = True

        # --------------------------------------------------------------------
        # COMPLETE OR SCHEDULE NEXT PAYOUT
        # --------------------------------------------------------------------

        if (
            current_day
            >= investment.cycle_days
        ):
            investment.status = "COMPLETED"

            investment.completed_at = now

            investment.next_payout_at = now

            break

        investment.next_payout_at = (
            investment.started_at
            + timedelta(
                days=current_day + 1
            )
        )

    return processed


# ============================================================================
# COMPLETE INVESTMENT
# ============================================================================


def complete_investment(
    db: Session,
    investment: Investment,
) -> bool:
    """
    Return the original investment principal
    to the user's main wallet.

    This should only happen after all profit
    days have been processed.
    """

    if investment.status != "ACTIVE":
        return False

    if (
        investment.days_completed
        < investment.cycle_days
    ):
        return False

    # ------------------------------------------------------------------------
    # LOCK WALLET
    # ------------------------------------------------------------------------

    wallet = db.scalar(
        select(Wallet)
        .where(
            Wallet.user_id
            == investment.user_id
        )
        .with_for_update()
    )

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail=(
                f"Wallet not found for user "
                f"{investment.user_id}."
            ),
        )

    # ------------------------------------------------------------------------
    # RETURN PRINCIPAL
    # ------------------------------------------------------------------------

    principal = Decimal(
        str(investment.amount)
    )

    balance_before = Decimal(
        str(wallet.main_balance or 0)
    )

    balance_after = (
        balance_before + principal
    )

    wallet.main_balance = (
        balance_after
    )

    wallet.available_balance = (
        calculate_available_balance(wallet)
    )

    # ------------------------------------------------------------------------
    # MARK COMPLETED
    # ------------------------------------------------------------------------

    completed_at = datetime.utcnow()

    investment.status = "COMPLETED"

    investment.completed_at = (
        completed_at
    )

    investment.next_payout_at = (
        completed_at
    )

    # ------------------------------------------------------------------------
    # RECORD PRINCIPAL RETURN
    # ------------------------------------------------------------------------

    transaction = Transaction(
        user_id=investment.user_id,
        transaction_type="INVESTMENT_RETURN",
        amount=principal,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=(
            f"Investment #{investment.id} "
            f"principal returned after "
            f"{investment.cycle_days}-day cycle"
        ),
    )

    db.add(transaction)

    return True


# ============================================================================
# PROCESS ALL DUE INVESTMENTS
# ============================================================================


def process_due_investments(
    db: Session,
    now: datetime | None = None,
) -> dict:
    """
    Process all ACTIVE investments whose
    next payout is currently due.

    This function is intended for the
    background investment worker.

    Returns processing statistics.
    """

    if now is None:
        now = datetime.utcnow()

    # ------------------------------------------------------------------------
    # FIND DUE INVESTMENTS
    # ------------------------------------------------------------------------

    investments = db.scalars(
        select(Investment)
        .where(
            Investment.status == "ACTIVE",
            Investment.next_payout_at <= now,
        )
        .order_by(
            Investment.next_payout_at.asc()
        )
        .with_for_update()
    ).all()

    processed_count = 0
    completed_count = 0
    failed_count = 0

    # ------------------------------------------------------------------------
    # PROCESS EACH INVESTMENT
    # ------------------------------------------------------------------------

    for investment in investments:
        try:
            processed = (
                process_investment_payout(
                    db=db,
                    investment=investment,
                    now=now,
                )
            )

            if processed:
                processed_count += 1

            # ----------------------------------------------------------------
            # RETURN PRINCIPAL AFTER FINAL PAYOUT
            # ----------------------------------------------------------------

            if (
                investment.status == "COMPLETED"
                and investment.completed_at
                is not None
            ):
                # The final payout function marks
                # the investment completed before
                # principal return.
                #
                # We therefore handle principal
                # return separately only when the
                # principal has not already been
                # returned.
                principal_return_exists = db.scalar(
                    select(Transaction).where(
                        Transaction.user_id
                        == investment.user_id,
                        Transaction.transaction_type
                        == "INVESTMENT_RETURN",
                        Transaction.description.ilike(
                            f"%Investment #{investment.id}%"
                        ),
                    )
                )

                if not principal_return_exists:
                    complete_investment(
                        db=db,
                        investment=investment,
                    )

                    completed_count += 1

            db.commit()

        except Exception:
            db.rollback()

            failed_count += 1

    return {
        "processed": processed_count,
        "completed": completed_count,
        "failed": failed_count,
        "total_due": len(investments),
    }


# ============================================================================
# USER INVESTMENTS
# ============================================================================


def get_my_investments(
    db: Session,
    user_id: int,
):
    """
    Get all investments belonging to the current user.
    """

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


# ============================================================================
# SINGLE INVESTMENT
# ============================================================================


def get_my_investment(
    db: Session,
    user_id: int,
    investment_id: int,
):
    """
    Get one investment belonging to the current user.
    """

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


# ============================================================================
# INVESTMENT PAYOUT HISTORY
# ============================================================================


def get_investment_payouts(
    db: Session,
    user_id: int,
    investment_id: int,
):
    """
    Get payout history for an investment
    owned by the current user.
    """

    # ------------------------------------------------------------------------
    # VERIFY OWNERSHIP
    # ------------------------------------------------------------------------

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

    # ------------------------------------------------------------------------
    # GET PAYOUTS
    # ------------------------------------------------------------------------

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
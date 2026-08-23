from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import Investment
from app.models.investment_payout import InvestmentPayout
from app.models.transaction import Transaction
from app.models.wallet import Wallet

from app.services.wallet_service import (
    credit_investment_balance,
    create_transaction_reference,
)


def process_investment_payouts(
    db: Session,
) -> int:
    """
    Process investment payouts that are currently due.

    Daily payout:
        - Credits the daily investment profit.
        - Records the payout.
        - Updates investment progress.

    Final day:
        - Credits the final daily profit.
        - Returns the original investment principal
          to the user's main wallet.
        - Marks the investment as COMPLETED.

    Returns:
        Number of investment payout days processed.
    """

    now = datetime.utcnow()
    processed_count = 0

    investments = db.scalars(
        select(Investment)
        .where(
            Investment.status == "ACTIVE",
            Investment.next_payout_at <= now,
            Investment.days_completed < Investment.cycle_days,
        )
        .with_for_update()
    ).all()

    try:
        for investment in investments:

            # ---------------------------------------------------------
            # DETERMINE CURRENT PAYOUT DAY
            # ---------------------------------------------------------

            daily_profit = Decimal(
                str(investment.daily_profit or 0)
            )

            investment_amount = Decimal(
                str(investment.amount or 0)
            )

            current_day = (
                investment.days_completed + 1
            )

            # ---------------------------------------------------------
            # PREVENT DUPLICATE PAYOUT
            # ---------------------------------------------------------

            existing_payout = db.scalar(
                select(InvestmentPayout).where(
                    InvestmentPayout.investment_id
                    == investment.id,
                    InvestmentPayout.day_number
                    == current_day,
                )
            )

            if existing_payout:
                continue

            # ---------------------------------------------------------
            # CREDIT DAILY PROFIT
            # ---------------------------------------------------------

            credit_investment_balance(
                db=db,
                user_id=investment.user_id,
                amount=daily_profit,
                description=(
                    f"Investment #{investment.id} "
                    f"day {current_day}/"
                    f"{investment.cycle_days} "
                    f"profit"
                ),
            )

            # ---------------------------------------------------------
            # CREATE DAILY PAYOUT RECORD
            # ---------------------------------------------------------

            payout = InvestmentPayout(
                investment_id=investment.id,
                user_id=investment.user_id,
                day_number=current_day,
                amount=daily_profit,
                status="PAID",
                paid_at=now,
            )

            db.add(payout)

            # ---------------------------------------------------------
            # UPDATE INVESTMENT PROFIT
            # ---------------------------------------------------------

            investment.days_completed = current_day

            investment.total_profit = (
                Decimal(
                    str(
                        investment.total_profit
                        or 0
                    )
                )
                + daily_profit
            )

            # ---------------------------------------------------------
            # FINAL DAY
            # ---------------------------------------------------------

            if current_day >= investment.cycle_days:

                # -----------------------------------------------------
                # LOCK USER WALLET
                # -----------------------------------------------------

                wallet = db.scalar(
                    select(Wallet)
                    .where(
                        Wallet.user_id
                        == investment.user_id
                    )
                    .with_for_update()
                )

                if not wallet:
                    raise ValueError(
                        f"Wallet not found for user "
                        f"{investment.user_id}."
                    )

                # -----------------------------------------------------
                # RETURN ORIGINAL PRINCIPAL
                # -----------------------------------------------------

                main_balance_before = Decimal(
                    str(wallet.main_balance or 0)
                )

                main_balance_after = (
                    main_balance_before
                    + investment_amount
                )

                wallet.main_balance = (
                    main_balance_after
                )

                wallet.available_balance = (
                    main_balance_after
                )

                # -----------------------------------------------------
                # RECORD PRINCIPAL RETURN
                # -----------------------------------------------------

                principal_transaction = Transaction(
                    user_id=investment.user_id,
                    transaction_type="INVESTMENT_PRINCIPAL",
                    amount=investment_amount,
                    balance_before=(
                        main_balance_before
                    ),
                    balance_after=(
                        main_balance_after
                    ),
                    status="COMPLETED",
                    reference=create_transaction_reference(),
                    description=(
                        f"Investment #{investment.id} "
                        f"principal returned after "
                        f"completion"
                    ),
                )

                db.add(principal_transaction)

                # -----------------------------------------------------
                # COMPLETE INVESTMENT
                # -----------------------------------------------------

                investment.status = "COMPLETED"

                investment.completed_at = now

                investment.next_payout_at = now

            else:

                # -----------------------------------------------------
                # SCHEDULE NEXT DAILY PAYOUT
                # -----------------------------------------------------

                investment.next_payout_at = (
                    investment.next_payout_at
                    + timedelta(days=1)
                )

            processed_count += 1

        # -------------------------------------------------------------
        # SAVE ALL CHANGES ATOMICALLY
        # -------------------------------------------------------------

        db.commit()

        return processed_count

    except Exception:
        db.rollback()
        raise
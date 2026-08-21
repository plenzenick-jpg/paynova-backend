from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import Investment
from app.models.investment_payout import InvestmentPayout
from app.services.wallet_service import credit_investment_balance


def process_investment_payouts(
    db: Session,
) -> int:
    """
    Process investment payouts that are currently due.

    Returns the number of payouts processed.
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

    for investment in investments:

        # -----------------------------------------------------
        # DETERMINE TODAY'S PAYOUT
        # -----------------------------------------------------

        daily_profit = Decimal(
            str(investment.daily_profit)
        )

        current_day = (
            investment.days_completed + 1
        )

        # -----------------------------------------------------
        # PREVENT DUPLICATE PAYOUT
        # -----------------------------------------------------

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

        # -----------------------------------------------------
        # CREDIT INVESTMENT BALANCE
        # -----------------------------------------------------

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

        # -----------------------------------------------------
        # CREATE PAYOUT RECORD
        # -----------------------------------------------------

        payout = InvestmentPayout(
            investment_id=investment.id,
            user_id=investment.user_id,
            day_number=current_day,
            amount=daily_profit,
            status="PAID",
            paid_at=now,
        )

        db.add(payout)

        # -----------------------------------------------------
        # UPDATE INVESTMENT
        # -----------------------------------------------------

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

        processed_count += 1

        # -----------------------------------------------------
        # FINAL DAY
        # -----------------------------------------------------

        if current_day >= investment.cycle_days:

            investment.status = "COMPLETED"

            investment.completed_at = now

            investment.next_payout_at = now

        else:

            investment.next_payout_at = (
                investment.next_payout_at
                + timedelta(days=1)
            )

    db.commit()

    return processed_count
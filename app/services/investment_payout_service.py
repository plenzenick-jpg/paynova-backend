from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import Investment
from app.services.wallet_service import credit_wallet


def process_investment_payouts(db: Session) -> int:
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
        # PAY TODAY'S RETURN
        # -----------------------------------------------------

        daily_profit = Decimal(
            str(investment.daily_profit)
        )

        current_day = investment.days_completed + 1

        credit_wallet(
            db=db,
            user_id=investment.user_id,
            amount=daily_profit,
            transaction_type="INVESTMENT_PROFIT",
            description=(
                f"Investment #{investment.id} "
                f"day {current_day}/{investment.cycle_days} "
                f"profit"
            ),
        )

        # -----------------------------------------------------
        # UPDATE INVESTMENT
        # -----------------------------------------------------

        investment.days_completed = current_day

        investment.total_profit = (
            Decimal(str(investment.total_profit or 0))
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
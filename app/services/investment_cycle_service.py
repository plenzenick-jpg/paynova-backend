from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import Investment
from app.models.investment_payout import InvestmentPayout
from app.models.wallet import Wallet
from app.services.wallet_service import create_transaction_reference
from app.models.transaction import Transaction


def process_due_investments(db: Session) -> int:
    now = datetime.utcnow()

    investments = db.scalars(
        select(Investment)
        .where(
            Investment.status == "ACTIVE",
            Investment.next_payout_at <= now,
        )
        .with_for_update()
    ).all()

    processed_count = 0

    for investment in investments:

        # -----------------------------------------------------
        # DETERMINE NEXT PAYOUT DAY
        # -----------------------------------------------------

        day_number = investment.days_completed + 1

        if day_number > investment.cycle_days:
            investment.status = "COMPLETED"
            investment.completed_at = now
            continue

        # -----------------------------------------------------
        # PREVENT DUPLICATE PAYOUT
        # -----------------------------------------------------

        existing_payout = db.scalar(
            select(InvestmentPayout).where(
                InvestmentPayout.investment_id
                == investment.id,
                InvestmentPayout.day_number
                == day_number,
            )
        )

        if existing_payout:
            investment.days_completed = day_number

            if day_number >= investment.cycle_days:
                investment.status = "COMPLETED"
                investment.completed_at = now
            else:
                investment.next_payout_at = (
                    investment.next_payout_at
                    + timedelta(days=1)
                )

            continue

        # -----------------------------------------------------
        # LOCK USER WALLET
        # -----------------------------------------------------

        wallet = db.scalar(
            select(Wallet)
            .where(
                Wallet.user_id == investment.user_id,
            )
            .with_for_update()
        )

        if not wallet:
            continue

        daily_profit = Decimal(
            str(investment.daily_profit)
        )

        # -----------------------------------------------------
        # CREDIT INVESTMENT BALANCE
        # -----------------------------------------------------

        investment_balance = Decimal(
            str(wallet.investment_balance or 0)
        )

        wallet.investment_balance = (
            investment_balance + daily_profit
        )

        # -----------------------------------------------------
        # UPDATE INVESTMENT
        # -----------------------------------------------------

        investment.total_profit = (
            Decimal(str(investment.total_profit or 0))
            + daily_profit
        )

        investment.days_completed = day_number

        # -----------------------------------------------------
        # CREATE PAYOUT RECORD
        # -----------------------------------------------------

        payout = InvestmentPayout(
            investment_id=investment.id,
            user_id=investment.user_id,
            day_number=day_number,
            amount=daily_profit,
            status="PAID",
            paid_at=now,
        )

        db.add(payout)

        # -----------------------------------------------------
        # TRANSACTION HISTORY
        # -----------------------------------------------------

        transaction = Transaction(
            user_id=investment.user_id,
            transaction_type="INVESTMENT_PROFIT",
            amount=daily_profit,
            balance_before=investment_balance,
            balance_after=(
                investment_balance + daily_profit
            ),
            status="COMPLETED",
            reference=create_transaction_reference(),
            description=(
                f"Day {day_number} investment profit "
                f"for Investment #{investment.id}"
            ),
        )

        db.add(transaction)

        # -----------------------------------------------------
        # COMPLETE OR SCHEDULE NEXT DAY
        # -----------------------------------------------------

        if day_number >= investment.cycle_days:

            investment.status = "COMPLETED"
            investment.completed_at = now
            investment.next_payout_at = now

        else:

            investment.next_payout_at = (
                investment.next_payout_at
                + timedelta(days=1)
            )

        processed_count += 1

    db.commit()

    return processed_count
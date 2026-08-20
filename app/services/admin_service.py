from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.deposit import Deposit
from app.models.user import User
from app.models.wallet import Wallet
from app.models.withdrawal import Withdrawal


def get_admin_dashboard(
    db: Session,
):
    total_users = db.scalar(
        select(func.count(User.id))
    ) or 0

    active_users = db.scalar(
        select(func.count(User.id))
        .where(User.is_active.is_(True))
    ) or 0

    verified_users = db.scalar(
        select(func.count(User.id))
        .where(User.is_verified.is_(True))
    ) or 0

    total_wallet_balance = db.scalar(
        select(
            func.coalesce(
                func.sum(Wallet.main_balance),
                0,
            )
        )
    )

    total_task_balance = db.scalar(
        select(
            func.coalesce(
                func.sum(Wallet.task_balance),
                0,
            )
        )
    )

    total_investment_balance = db.scalar(
        select(
            func.coalesce(
                func.sum(Wallet.investment_balance),
                0,
            )
        )
    )

    pending_deposits = db.scalar(
        select(func.count(Deposit.id))
        .where(
            Deposit.status == "PENDING",
        )
    ) or 0

    pending_withdrawals = db.scalar(
        select(func.count(Withdrawal.id))
        .where(
            Withdrawal.status == "PENDING",
        )
    ) or 0

    pending_deposit_amount = db.scalar(
        select(
            func.coalesce(
                func.sum(Deposit.amount),
                0,
            )
        )
        .where(
            Deposit.status == "PENDING",
        )
    )

    pending_withdrawal_amount = db.scalar(
        select(
            func.coalesce(
                func.sum(Withdrawal.amount),
                0,
            )
        )
        .where(
            Withdrawal.status == "PENDING",
        )
    )

    return {
        "total_users": total_users,
        "active_users": active_users,
        "verified_users": verified_users,

        "total_wallet_balance": Decimal(
            str(total_wallet_balance or 0)
        ),

        "total_task_balance": Decimal(
            str(total_task_balance or 0)
        ),

        "total_investment_balance": Decimal(
            str(total_investment_balance or 0)
        ),

        "pending_deposits": pending_deposits,
        "pending_withdrawals": pending_withdrawals,

        "pending_deposit_amount": Decimal(
            str(pending_deposit_amount or 0)
        ),

        "pending_withdrawal_amount": Decimal(
            str(pending_withdrawal_amount or 0)
        ),
    }
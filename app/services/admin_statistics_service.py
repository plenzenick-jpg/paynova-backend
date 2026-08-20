from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.wallet import Wallet
from app.models.deposit import Deposit
from app.models.withdrawal import Withdrawal
from app.models.transaction import Transaction
from app.models.referral import Referral
from app.models.investment import Investment


def get_admin_statistics(
    db: Session,
):
    # ========================================================
    # USERS
    # ========================================================

    total_users = db.scalar(
        select(func.count(User.id))
    ) or 0

    active_users = db.scalar(
        select(func.count(User.id))
        .where(
            User.is_active.is_(True)
        )
    ) or 0

    verified_users = db.scalar(
        select(func.count(User.id))
        .where(
            User.is_verified.is_(True)
        )
    ) or 0

    # ========================================================
    # WALLET BALANCES
    # ========================================================

    total_main_balance = db.scalar(
        select(
            func.coalesce(
                func.sum(Wallet.main_balance),
                0,
            )
        )
    ) or 0

    total_task_balance = db.scalar(
        select(
            func.coalesce(
                func.sum(Wallet.task_balance),
                0,
            )
        )
    ) or 0

    total_investment_balance = db.scalar(
        select(
            func.coalesce(
                func.sum(Wallet.investment_balance),
                0,
            )
        )
    ) or 0

    # ========================================================
    # DEPOSITS
    # ========================================================

    total_deposits = db.scalar(
        select(func.count(Deposit.id))
    ) or 0

    pending_deposits = db.scalar(
        select(func.count(Deposit.id))
        .where(
            Deposit.status == "PENDING"
        )
    ) or 0

    approved_deposits = db.scalar(
        select(func.count(Deposit.id))
        .where(
            Deposit.status == "APPROVED"
        )
    ) or 0

    rejected_deposits = db.scalar(
        select(func.count(Deposit.id))
        .where(
            Deposit.status == "REJECTED"
        )
    ) or 0

    approved_deposit_amount = db.scalar(
        select(
            func.coalesce(
                func.sum(Deposit.amount),
                0,
            )
        )
        .where(
            Deposit.status == "APPROVED"
        )
    ) or 0

    # ========================================================
    # WITHDRAWALS
    # ========================================================

    total_withdrawals = db.scalar(
        select(func.count(Withdrawal.id))
    ) or 0

    pending_withdrawals = db.scalar(
        select(func.count(Withdrawal.id))
        .where(
            Withdrawal.status == "PENDING"
        )
    ) or 0

    approved_withdrawals = db.scalar(
        select(func.count(Withdrawal.id))
        .where(
            Withdrawal.status == "APPROVED"
        )
    ) or 0

    rejected_withdrawals = db.scalar(
        select(func.count(Withdrawal.id))
        .where(
            Withdrawal.status == "REJECTED"
        )
    ) or 0

    approved_withdrawal_amount = db.scalar(
        select(
            func.coalesce(
                func.sum(Withdrawal.amount),
                0,
            )
        )
        .where(
            Withdrawal.status == "APPROVED"
        )
    ) or 0

    # ========================================================
    # REFERRALS
    # ========================================================

    total_referrals = db.scalar(
        select(func.count(Referral.id))
    ) or 0

    pending_referrals = db.scalar(
        select(func.count(Referral.id))
        .where(
            Referral.status == "PENDING"
        )
    ) or 0

    qualified_referrals = db.scalar(
        select(func.count(Referral.id))
        .where(
            Referral.status == "QUALIFIED"
        )
    ) or 0

    rewarded_referrals = db.scalar(
        select(func.count(Referral.id))
        .where(
            Referral.status == "REWARDED"
        )
    ) or 0

    referral_rewards_paid = db.scalar(
        select(
            func.coalesce(
                func.sum(
                    Referral.reward_amount
                ),
                0,
            )
        )
        .where(
            Referral.reward_paid.is_(True)
        )
    ) or 0

    # ========================================================
    # INVESTMENTS
    # ========================================================

    total_investments = db.scalar(
        select(func.count(Investment.id))
    ) or 0

    active_investments = db.scalar(
        select(func.count(Investment.id))
        .where(
            Investment.status == "ACTIVE"
        )
    ) or 0

    total_investment_amount = db.scalar(
        select(
            func.coalesce(
                func.sum(Investment.amount),
                0,
            )
        )
    ) or 0

    # ========================================================
    # TRANSACTIONS
    # ========================================================

    total_transactions = db.scalar(
        select(func.count(Transaction.id))
    ) or 0

        # ========================================================
    # RECENT USERS
    # ========================================================

    recent_users = db.scalars(
        select(User)
        .order_by(
            User.created_at.desc()
        )
        .limit(10)
    ).all()

    # ========================================================
    # RECENT DEPOSITS
    # ========================================================

    recent_deposits = db.scalars(
        select(Deposit)
        .order_by(
            Deposit.created_at.desc()
        )
        .limit(10)
    ).all()

    # ========================================================
    # RECENT WITHDRAWALS
    # ========================================================

    recent_withdrawals = db.scalars(
        select(Withdrawal)
        .order_by(
            Withdrawal.created_at.desc()
        )
        .limit(10)
    ).all()

    # ========================================================
    # RECENT TRANSACTIONS
    # ========================================================

    recent_transactions = db.scalars(
        select(Transaction)
        .order_by(
            Transaction.created_at.desc()
        )
        .limit(10)
    ).all()

    # ========================================================
    # RETURN STATISTICS
    # ========================================================

    return {
        "users": {
            "total": total_users,
            "active": active_users,
            "verified": verified_users,
        },

        "wallets": {
            "main_balance": Decimal(
                str(total_main_balance)
            ),
            "task_balance": Decimal(
                str(total_task_balance)
            ),
            "investment_balance": Decimal(
                str(total_investment_balance)
            ),
        },

        "deposits": {
            "total": total_deposits,
            "pending": pending_deposits,
            "approved": approved_deposits,
            "rejected": rejected_deposits,
            "approved_amount": Decimal(
                str(approved_deposit_amount)
            ),
        },

        "withdrawals": {
            "total": total_withdrawals,
            "pending": pending_withdrawals,
            "approved": approved_withdrawals,
            "rejected": rejected_withdrawals,
            "approved_amount": Decimal(
                str(approved_withdrawal_amount)
            ),
        },

        "referrals": {
            "total": total_referrals,
            "pending": pending_referrals,
            "qualified": qualified_referrals,
            "rewarded": rewarded_referrals,
            "rewards_paid": Decimal(
                str(referral_rewards_paid)
            ),
        },

        "investments": {
            "total": total_investments,
            "active": active_investments,
            "total_amount": Decimal(
                str(total_investment_amount)
            ),
        },

        "transactions": {
            "total": total_transactions,
        },

        "recent_activity": {
            "users": [
                {
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "role": user.role,
                    "is_active": user.is_active,
                    "created_at": user.created_at,
                }
                for user in recent_users
            ],

            "deposits": [
                {
                    "id": deposit.id,
                    "user_id": deposit.user_id,
                    "amount": Decimal(
                        str(deposit.amount)
                    ),
                    "status": deposit.status,
                    "reference": deposit.reference,
                    "created_at": deposit.created_at,
                }
                for deposit in recent_deposits
            ],

            "withdrawals": [
                {
                    "id": withdrawal.id,
                    "user_id": withdrawal.user_id,
                    "amount": Decimal(
                        str(withdrawal.amount)
                    ),
                    "balance_type": withdrawal.balance_type,
                    "status": withdrawal.status,
                    "reference": withdrawal.reference,
                    "created_at": withdrawal.created_at,
                }
                for withdrawal in recent_withdrawals
            ],

            "transactions": [
                {
                    "id": transaction.id,
                    "user_id": transaction.user_id,
                    "transaction_type": (
                        transaction.transaction_type
                    ),
                    "amount": Decimal(
                        str(transaction.amount)
                    ),
                    "status": transaction.status,
                    "reference": transaction.reference,
                    "created_at": transaction.created_at,
                }
                for transaction in recent_transactions
            ],
        },
    }
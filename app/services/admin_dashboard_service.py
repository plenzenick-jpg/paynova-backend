from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.wallet import Wallet
from app.models.transaction import Transaction
from app.models.deposit import Deposit
from app.models.withdrawal import Withdrawal
from app.models.investment import Investment
from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.referral import Referral
from app.models.deposit_account import DepositAccount

from app.schemas.admin_dashboard import (
    AdminDashboardResponse,
)


ZERO = Decimal("0.00")


def _decimal(value) -> Decimal:
    if value is None:
        return ZERO

    return Decimal(str(value))


def _count(
    db: Session,
    model,
) -> int:
    return (
        db.query(func.count(model.id))
        .scalar()
        or 0
    )


def _sum(
    db: Session,
    model,
    column,
) -> Decimal:
    value = (
        db.query(func.coalesce(func.sum(column), 0))
        .scalar()
    )

    return _decimal(value)


def _count_status(
    db: Session,
    model,
    status_column,
    status: str,
) -> int:
    return (
        db.query(func.count(model.id))
        .filter(
            func.lower(status_column)
            == status.lower()
        )
        .scalar()
        or 0
    )


def _sum_status(
    db: Session,
    model,
    amount_column,
    status_column,
    status: str,
) -> Decimal:
    value = (
        db.query(
            func.coalesce(
                func.sum(amount_column),
                0,
            )
        )
        .filter(
            func.lower(status_column)
            == status.lower()
        )
        .scalar()
    )

    return _decimal(value)


def get_admin_dashboard_stats(
    db: Session,
) -> AdminDashboardResponse:

    # ============================================================
    # USERS
    # ============================================================

    total_users = _count(db, User)

    active_users = (
        db.query(func.count(User.id))
        .filter(User.is_active.is_(True))
        .scalar()
        or 0
    )

    inactive_users = (
        db.query(func.count(User.id))
        .filter(User.is_active.is_(False))
        .scalar()
        or 0
    )

    verified_users = (
        db.query(func.count(User.id))
        .filter(User.is_verified.is_(True))
        .scalar()
        or 0
    )

    unverified_users = (
        db.query(func.count(User.id))
        .filter(User.is_verified.is_(False))
        .scalar()
        or 0
    )

    admin_users = (
        db.query(func.count(User.id))
        .filter(
            User.role.in_(["OWNER", "ADMIN"])
        )
        .scalar()
        or 0
    )

    # ============================================================
    # WALLET
    # ============================================================

    total_main_balance = _sum(
        db,
        Wallet,
        Wallet.main_balance,
    )

    total_task_balance = _sum(
        db,
        Wallet,
        Wallet.task_balance,
    )

    total_investment_balance = _sum(
        db,
        Wallet,
        Wallet.investment_balance,
    )

    total_available_balance = _sum(
        db,
        Wallet,
        Wallet.available_balance,
    )

    total_wallet_balance = (
        total_main_balance
        + total_task_balance
        + total_investment_balance
    )

    # ============================================================
    # TRANSACTIONS
    # ============================================================

    total_transactions = _count(
        db,
        Transaction,
    )

    completed_transactions = (
        db.query(func.count(Transaction.id))
        .filter(
            func.lower(Transaction.status)
            .in_(
                [
                    "completed",
                    "success",
                    "successful",
                    "approved",
                    "processed",
                ]
            )
        )
        .scalar()
        or 0
    )

    pending_transactions = (
        db.query(func.count(Transaction.id))
        .filter(
            func.lower(Transaction.status)
            .in_(
                [
                    "pending",
                    "processing",
                    "review",
                ]
            )
        )
        .scalar()
        or 0
    )

    failed_transactions = (
        db.query(func.count(Transaction.id))
        .filter(
            func.lower(Transaction.status)
            .in_(
                [
                    "failed",
                    "rejected",
                    "cancelled",
                    "canceled",
                ]
            )
        )
        .scalar()
        or 0
    )

    # Transaction types are intentionally handled broadly
    # because the project uses different transaction types
    # across wallet operations.

    credit_types = [
        "CREDIT",
        "DEPOSIT",
        "BONUS",
        "REWARD",
        "REFUND",
        "EARNING",
        "PROFIT",
        "CASHBACK",
    ]

    debit_types = [
        "DEBIT",
        "WITHDRAWAL",
        "PAYMENT",
        "PURCHASE",
        "INVESTMENT",
        "FEE",
    ]

    total_credits = _sum_transaction_types(
        db,
        credit_types,
    )

    total_debits = _sum_transaction_types(
        db,
        debit_types,
    )

    # ============================================================
    # DEPOSITS
    # ============================================================

    total_deposits = _count(
        db,
        Deposit,
    )

    pending_deposits = _count_status(
        db,
        Deposit,
        Deposit.status,
        "pending",
    )

    approved_deposits = _count_status_group(
        db,
        Deposit,
        Deposit.status,
        [
            "approved",
            "completed",
            "success",
            "successful",
        ],
    )

    rejected_deposits = _count_status_group(
        db,
        Deposit,
        Deposit.status,
        [
            "rejected",
            "failed",
            "cancelled",
            "canceled",
        ],
    )

    total_deposit_amount = _sum(
        db,
        Deposit,
        Deposit.amount,
    )

    pending_deposit_amount = _sum_status(
        db,
        Deposit,
        Deposit.amount,
        Deposit.status,
        "pending",
    )

    approved_deposit_amount = _sum_status_group(
        db,
        Deposit,
        Deposit.amount,
        Deposit.status,
        [
            "approved",
            "completed",
            "success",
            "successful",
        ],
    )

    # ============================================================
    # WITHDRAWALS
    # ============================================================

    total_withdrawals = _count(
        db,
        Withdrawal,
    )

    pending_withdrawals = _count_status(
        db,
        Withdrawal,
        Withdrawal.status,
        "pending",
    )

    approved_withdrawals = _count_status_group(
        db,
        Withdrawal,
        Withdrawal.status,
        [
            "approved",
            "completed",
            "success",
            "successful",
        ],
    )

    rejected_withdrawals = _count_status_group(
        db,
        Withdrawal,
        Withdrawal.status,
        [
            "rejected",
            "failed",
            "cancelled",
            "canceled",
        ],
    )

    processing_withdrawals = _count_status_group(
        db,
        Withdrawal,
        Withdrawal.status,
        [
            "processing",
            "processed",
        ],
    )

    total_withdrawal_amount = _sum(
        db,
        Withdrawal,
        Withdrawal.amount,
    )

    pending_withdrawal_amount = _sum_status(
        db,
        Withdrawal,
        Withdrawal.amount,
        Withdrawal.status,
        "pending",
    )

    approved_withdrawal_amount = _sum_status_group(
        db,
        Withdrawal,
        Withdrawal.amount,
        Withdrawal.status,
        [
            "approved",
            "completed",
            "success",
            "successful",
        ],
    )

    # ============================================================
    # INVESTMENTS
    # ============================================================

    total_investments = _count(
        db,
        Investment,
    )

    active_investments = _count_status_group(
        db,
        Investment,
        Investment.status,
        [
            "active",
            "running",
            "in_progress",
        ],
    )

    completed_investments = _count_status_group(
        db,
        Investment,
        Investment.status,
        [
            "completed",
            "complete",
            "finished",
        ],
    )

    total_investment_amount = _sum(
        db,
        Investment,
        Investment.amount,
    )

    active_investment_amount = _sum_status_group(
        db,
        Investment,
        Investment.amount,
        Investment.status,
        [
            "active",
            "running",
            "in_progress",
        ],
    )

    # ============================================================
    # TASK WALLET
    # ============================================================

    total_tasks = _count(
        db,
        Task,
    )

    active_tasks = (
        db.query(func.count(Task.id))
        .filter(Task.is_active.is_(True))
        .scalar()
        or 0
    )

    total_task_claims = _count(
        db,
        TaskClaim,
    )

    pending_task_claims = _count_status_group(
        db,
        TaskClaim,
        TaskClaim.status,
        [
            "pending",
            "submitted",
            "under_review",
        ],
    )

    completed_task_claims = _count_status_group(
        db,
        TaskClaim,
        TaskClaim.status,
        [
            "completed",
            "approved",
            "verified",
        ],
    )

    total_task_rewards = _sum_task_rewards(
        db,
    )

    # ============================================================
    # REFERRALS
    # ============================================================

    total_referrals = _count(
        db,
        Referral,
    )

    pending_referrals = _count_status_group(
        db,
        Referral,
        Referral.status,
        ["pending"],
    )

    qualified_referrals = _count_status_group(
        db,
        Referral,
        Referral.status,
        [
            "qualified",
            "rewarded",
            "completed",
        ],
    )

    rewarded_referrals = (
        db.query(func.count(Referral.id))
        .filter(
            Referral.reward_paid.is_(True)
        )
        .scalar()
        or 0
    )

    total_referral_rewards = _sum(
        db,
        Referral,
        Referral.reward_amount,
    )

    # ============================================================
    # DEPOSIT ACCOUNT
    # ============================================================

    deposit_account_configured = (
        db.query(DepositAccount.id)
        .filter(
            DepositAccount.is_active.is_(True)
        )
        .first()
        is not None
    )

    # ============================================================
    # RESPONSE
    # ============================================================

    return AdminDashboardResponse(
        total_users=total_users,
        active_users=active_users,
        inactive_users=inactive_users,
        verified_users=verified_users,
        unverified_users=unverified_users,
        admin_users=admin_users,

        total_wallet_balance=total_wallet_balance,
        total_main_balance=total_main_balance,
        total_task_balance=total_task_balance,
        total_investment_balance=total_investment_balance,
        total_available_balance=total_available_balance,

        total_transactions=total_transactions,
        completed_transactions=completed_transactions,
        pending_transactions=pending_transactions,
        failed_transactions=failed_transactions,
        total_credits=total_credits,
        total_debits=total_debits,

        total_deposits=total_deposits,
        pending_deposits=pending_deposits,
        approved_deposits=approved_deposits,
        rejected_deposits=rejected_deposits,
        total_deposit_amount=total_deposit_amount,
        pending_deposit_amount=pending_deposit_amount,
        approved_deposit_amount=approved_deposit_amount,

        total_withdrawals=total_withdrawals,
        pending_withdrawals=pending_withdrawals,
        approved_withdrawals=approved_withdrawals,
        rejected_withdrawals=rejected_withdrawals,
        processing_withdrawals=processing_withdrawals,
        total_withdrawal_amount=total_withdrawal_amount,
        pending_withdrawal_amount=pending_withdrawal_amount,
        approved_withdrawal_amount=approved_withdrawal_amount,

        total_investments=total_investments,
        active_investments=active_investments,
        completed_investments=completed_investments,
        total_investment_amount=total_investment_amount,
        active_investment_amount=active_investment_amount,

        total_tasks=total_tasks,
        active_tasks=active_tasks,
        total_task_claims=total_task_claims,
        pending_task_claims=pending_task_claims,
        completed_task_claims=completed_task_claims,
        total_task_rewards=total_task_rewards,

        total_referrals=total_referrals,
        pending_referrals=pending_referrals,
        qualified_referrals=qualified_referrals,
        rewarded_referrals=rewarded_referrals,
        total_referral_rewards=total_referral_rewards,

        deposit_account_configured=deposit_account_configured,
    )


# ============================================================
# HELPERS
# ============================================================

def _count_status_group(
    db: Session,
    model,
    status_column,
    statuses: list[str],
) -> int:
    normalized_statuses = [
        status.lower()
        for status in statuses
    ]

    return (
        db.query(func.count(model.id))
        .filter(
            func.lower(status_column).in_(
                normalized_statuses
            )
        )
        .scalar()
        or 0
    )


def _sum_status_group(
    db: Session,
    model,
    amount_column,
    status_column,
    statuses: list[str],
) -> Decimal:
    normalized_statuses = [
        status.lower()
        for status in statuses
    ]

    value = (
        db.query(
            func.coalesce(
                func.sum(amount_column),
                0,
            )
        )
        .filter(
            func.lower(status_column).in_(
                normalized_statuses
            )
        )
        .scalar()
    )

    return _decimal(value)


def _sum_transaction_types(
    db: Session,
    transaction_types: list[str],
) -> Decimal:
    normalized_types = [
        value.lower()
        for value in transaction_types
    ]

    value = (
        db.query(
            func.coalesce(
                func.sum(Transaction.amount),
                0,
            )
        )
        .filter(
            func.lower(
                Transaction.transaction_type
            ).in_(normalized_types)
        )
        .scalar()
    )

    return _decimal(value)


def _sum_task_rewards(
    db: Session,
) -> Decimal:
    """
    Task reward schemas/models have changed during development,
    so keep this helper isolated.

    If TaskClaim has a reward_amount column, use it.
    """

    if hasattr(TaskClaim, "reward_amount"):
        return _sum(
            db,
            TaskClaim,
            TaskClaim.reward_amount,
        )

    return ZERO
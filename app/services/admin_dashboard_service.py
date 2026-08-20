from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.deposit import Deposit
from app.models.investment import Investment
from app.models.referral import Referral
from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.user import User
from app.models.withdrawal import Withdrawal


# ============================================================
# ADMIN DASHBOARD STATISTICS
# ============================================================

def get_admin_dashboard_stats(
    db: Session,
):
    # --------------------------------------------------------
    # USERS
    # --------------------------------------------------------

    total_users = db.scalar(
        select(func.count(User.id))
    ) or 0

    active_users = db.scalar(
        select(func.count(User.id))
        .where(
            User.is_active.is_(True)
        )
    ) or 0

    inactive_users = db.scalar(
        select(func.count(User.id))
        .where(
            User.is_active.is_(False)
        )
    ) or 0

    # --------------------------------------------------------
    # DEPOSITS
    # --------------------------------------------------------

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

    total_deposited = db.scalar(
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

    # --------------------------------------------------------
    # WITHDRAWALS
    # --------------------------------------------------------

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

    total_withdrawn = db.scalar(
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

    # --------------------------------------------------------
    # TASKS
    # --------------------------------------------------------

    total_tasks = db.scalar(
        select(func.count(Task.id))
    ) or 0

    active_tasks = db.scalar(
        select(func.count(Task.id))
        .where(
            Task.is_active.is_(True)
        )
    ) or 0

    pending_task_proofs = db.scalar(
        select(func.count(TaskClaim.id))
        .where(
            TaskClaim.status == "SUBMITTED"
        )
    ) or 0

    completed_tasks = db.scalar(
        select(func.count(TaskClaim.id))
        .where(
            TaskClaim.status == "APPROVED",
            TaskClaim.reward_paid.is_(True),
        )
    ) or 0

    # --------------------------------------------------------
    # REFERRALS
    # --------------------------------------------------------

    total_referrals = db.scalar(
        select(func.count(Referral.id))
    ) or 0

    rewarded_referrals = db.scalar(
        select(func.count(Referral.id))
        .where(
            Referral.reward_paid.is_(True)
        )
    ) or 0

    total_referral_rewards = db.scalar(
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

    # --------------------------------------------------------
    # INVESTMENTS
    # --------------------------------------------------------

    total_investments = db.scalar(
        select(func.count(Investment.id))
    ) or 0

    # --------------------------------------------------------
    # RETURN
    # --------------------------------------------------------

    return {
        "users": {
            "total": total_users,
            "active": active_users,
            "inactive": inactive_users,
        },

        "deposits": {
            "pending": pending_deposits,
            "approved": approved_deposits,
            "total_deposited": total_deposited,
        },

        "withdrawals": {
            "pending": pending_withdrawals,
            "approved": approved_withdrawals,
            "total_withdrawn": total_withdrawn,
        },

        "tasks": {
            "total": total_tasks,
            "active": active_tasks,
            "pending_proofs": pending_task_proofs,
            "completed": completed_tasks,
        },

        "referrals": {
            "total": total_referrals,
            "rewarded": rewarded_referrals,
            "total_rewards": total_referral_rewards,
        },

        "investments": {
            "total": total_investments,
        },
    }
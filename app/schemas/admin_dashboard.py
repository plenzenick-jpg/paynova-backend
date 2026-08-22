from decimal import Decimal

from pydantic import BaseModel


class AdminDashboardResponse(BaseModel):
    # ============================================================
    # USERS
    # ============================================================

    total_users: int
    active_users: int
    inactive_users: int
    verified_users: int
    unverified_users: int
    admin_users: int

    # ============================================================
    # WALLET
    # ============================================================

    total_wallet_balance: Decimal
    total_main_balance: Decimal
    total_task_balance: Decimal
    total_investment_balance: Decimal
    total_available_balance: Decimal

    # ============================================================
    # TRANSACTIONS
    # ============================================================

    total_transactions: int
    completed_transactions: int
    pending_transactions: int
    failed_transactions: int

    total_credits: Decimal
    total_debits: Decimal

    # ============================================================
    # DEPOSITS
    # ============================================================

    total_deposits: int
    pending_deposits: int
    approved_deposits: int
    rejected_deposits: int

    total_deposit_amount: Decimal
    pending_deposit_amount: Decimal
    approved_deposit_amount: Decimal

    # ============================================================
    # WITHDRAWALS
    # ============================================================

    total_withdrawals: int
    pending_withdrawals: int
    approved_withdrawals: int
    rejected_withdrawals: int
    processing_withdrawals: int

    total_withdrawal_amount: Decimal
    pending_withdrawal_amount: Decimal
    approved_withdrawal_amount: Decimal

    # ============================================================
    # INVESTMENTS
    # ============================================================

    total_investments: int
    active_investments: int
    completed_investments: int

    total_investment_amount: Decimal
    active_investment_amount: Decimal

    # ============================================================
    # TASK WALLET
    # ============================================================

    total_tasks: int
    active_tasks: int
    total_task_claims: int
    pending_task_claims: int
    completed_task_claims: int

    total_task_rewards: Decimal

    # ============================================================
    # REFERRALS
    # ============================================================

    total_referrals: int
    pending_referrals: int
    qualified_referrals: int
    rewarded_referrals: int
    total_referral_rewards: Decimal

    # ============================================================
    # SYSTEM
    # ============================================================

    deposit_account_configured: bool
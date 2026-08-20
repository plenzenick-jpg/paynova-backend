from decimal import Decimal

from pydantic import BaseModel


class UserDashboardStats(BaseModel):
    total: int
    active: int
    inactive: int


class DepositDashboardStats(BaseModel):
    pending: int
    approved: int
    total_deposited: Decimal


class WithdrawalDashboardStats(BaseModel):
    pending: int
    approved: int
    total_withdrawn: Decimal


class TaskDashboardStats(BaseModel):
    total: int
    active: int
    pending_proofs: int
    completed: int


class ReferralDashboardStats(BaseModel):
    total: int
    rewarded: int
    total_rewards: Decimal


class InvestmentDashboardStats(BaseModel):
    total: int


class AdminDashboardResponse(BaseModel):
    users: UserDashboardStats
    deposits: DepositDashboardStats
    withdrawals: WithdrawalDashboardStats
    tasks: TaskDashboardStats
    referrals: ReferralDashboardStats
    investments: InvestmentDashboardStats
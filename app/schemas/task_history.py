from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class TaskHistoryItem(BaseModel):
    claim_id: int

    task_id: int
    task_title: str

    category: str

    reward: Decimal

    status: str

    reward_paid: bool

    claimed_at: datetime
    expires_at: datetime | None

    proof_submitted_at: datetime | None

    completed_at: datetime | None

    reviewed_at: datetime | None

    rejection_reason: str | None

    proof_type: str | None
    proof_url: str | None


class TaskHistoryResponse(BaseModel):
    items: list[TaskHistoryItem]

    total: int
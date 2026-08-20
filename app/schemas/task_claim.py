from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class TaskClaimResponse(BaseModel):
    id: int
    user_id: int
    task_id: int

    status: str

    reward: Decimal
    reward_paid: bool

    claimed_at: datetime
    expires_at: datetime | None = None

    proof_file_url: str | None = None
    proof_type: str | None = None
    proof_note: str | None = None
    proof_submitted_at: datetime | None = None

    completed_at: datetime | None = None
    verified_at: datetime | None = None

    reviewed_at: datetime | None = None
    rejection_reason: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class TaskProofResponse(BaseModel):
    message: str
    claim: TaskClaimResponse


class TaskClaimHistoryItem(BaseModel):
    claim_id: int
    task_id: int
    task_title: str

    status: str

    reward: Decimal
    reward_paid: bool

    claimed_at: datetime
    expires_at: datetime | None = None

    proof_submitted_at: datetime | None = None

    completed_at: datetime | None = None
    verified_at: datetime | None = None

    reviewed_at: datetime | None = None
    rejection_reason: str | None = None


class TaskClaimHistoryResponse(BaseModel):
    items: list[TaskClaimHistoryItem]
    total: int
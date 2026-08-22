from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


# ============================================================
# TASK RESPONSE
# ============================================================

class TaskResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    title: str
    description: str

    category: str
    tier: str

    access_price: Decimal
    reward: Decimal

    verification_type: str

    proof_required: bool
    proof_instructions: str | None

    verification_target: str | None

    task_url: str | None
    instructions: str | None

    is_active: bool

    max_completions: int | None
    completion_count: int

    claim_duration_minutes: int
    allow_repeat: bool

    created_at: datetime

# ============================================================
# TASK CLAIM RESPONSE
# ============================================================

class TaskClaimResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    user_id: int
    task_id: int

    status: str

    reward: Decimal
    reward_paid: bool

    claimed_at: datetime
    expires_at: datetime | None

    proof_submitted_at: datetime | None

    reviewed_at: datetime | None
    rejection_reason: str | None

    completed_at: datetime | None
    verified_at: datetime | None

    created_at: datetime
    updated_at: datetime


# ============================================================
# TASK MARKETPLACE RESPONSE
# ============================================================

# ============================================================
# TASK MARKETPLACE RESPONSE
# ============================================================

class TaskMarketplaceResponse(BaseModel):
    is_open: bool

    opens_at: str
    closes_at: str
    timezone: str
    current_time: str

    completed_today: int
    daily_limit: int

    # Task Access
    has_task_access: bool
    active_plan: TaskAccessPlanResponse | None

    # Available plans
    plans: list[TaskAccessPlanResponse]

    # Available tasks
    tasks: list[TaskResponse]

# ============================================================
# CLAIM RESPONSE
# ============================================================

class TaskClaimResult(BaseModel):
    message: str
    claim: TaskClaimResponse


# ============================================================
# PROOF RESPONSE
# ============================================================

class TaskProofResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    claim_id: int
    user_id: int
    task_id: int

    proof_type: str

    file_url: str
    file_name: str | None
    mime_type: str | None
    file_size: int | None

    note: str | None

    status: str
    rejection_reason: str | None

    reviewed_at: datetime | None

    created_at: datetime
    updated_at: datetime


# ============================================================
# PROOF SUBMISSION RESPONSE
# ============================================================

class TaskProofSubmissionResponse(BaseModel):
    message: str
    proof: TaskProofResponse
    claim: TaskClaimResponse

# ============================================================
# TASK ACCESS PLAN RESPONSE
# ============================================================

class TaskAccessPlanResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    name: str
    tier: str
    price: Decimal
    description: str | None
    is_active: bool
    created_at: datetime
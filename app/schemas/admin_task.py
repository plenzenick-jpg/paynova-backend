from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# CREATE TASK
# ============================================================

class AdminTaskCreateRequest(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=200,
    )

    description: str = Field(
        min_length=1,
    )

    category: str = Field(
        min_length=1,
        max_length=100,
    )

    tier: str = Field(
        min_length=1,
        max_length=50,
    )

    access_price: Decimal = Field(
        ge=0,
    )

    reward: Decimal = Field(
        gt=0,
    )

    verification_type: str = Field(
        min_length=1,
        max_length=50,
    )

    proof_required: bool = True

    proof_instructions: str | None = None

    verification_target: str | None = Field(
        default=None,
        max_length=500,
    )

    task_url: str | None = Field(
        default=None,
        max_length=500,
    )

    instructions: str | None = None

    is_active: bool = True

    max_completions: int | None = Field(
        default=None,
        ge=1,
    )

    claim_duration_minutes: int = Field(
        default=60,
        ge=1,
    )

    allow_repeat: bool = False


# ============================================================
# UPDATE TASK
# ============================================================

class AdminTaskUpdateRequest(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )

    description: str | None = None

    category: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    tier: str | None = Field(
        default=None,
        min_length=1,
        max_length=50,
    )

    access_price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    reward: Decimal | None = Field(
        default=None,
        gt=0,
    )

    verification_type: str | None = Field(
        default=None,
        min_length=1,
        max_length=50,
    )

    proof_required: bool | None = None

    proof_instructions: str | None = None

    verification_target: str | None = Field(
        default=None,
        max_length=500,
    )

    task_url: str | None = Field(
        default=None,
        max_length=500,
    )

    instructions: str | None = None

    is_active: bool | None = None

    max_completions: int | None = Field(
        default=None,
        ge=1,
    )

    claim_duration_minutes: int | None = Field(
        default=None,
        ge=1,
    )

    allow_repeat: bool | None = None


# ============================================================
# TASK RESPONSE
# ============================================================

class AdminTaskResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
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

    updated_at: datetime


# ============================================================
# REJECT TASK PROOF
# ============================================================

class RejectTaskProofRequest(BaseModel):
    reason: str = Field(
        min_length=1,
        max_length=1000,
    )


# ============================================================
# ADMIN TASK CLAIM
# ============================================================

class AdminTaskClaimResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int

    user_id: int

    task_id: int

    status: str

    reward: Decimal

    reward_paid: bool

    claimed_at: datetime

    completed_at: datetime | None = None

    verified_at: datetime | None = None
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TaskProofResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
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

    reviewed_by: int | None
    reviewed_at: datetime | None

    created_at: datetime
    updated_at: datetime
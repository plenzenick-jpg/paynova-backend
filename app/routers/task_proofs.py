from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    UploadFile,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.task import (
    TaskProofSubmissionResponse,
)

from app.services.task_proof_service import (
    submit_task_proof,
)


router = APIRouter(
    prefix="/tasks",
    tags=["Task Proofs"],
)


# ============================================================
# SUBMIT IMAGE / VIDEO PROOF
# ============================================================

@router.post(
    "/claims/{claim_id}/proof",
    response_model=TaskProofSubmissionResponse,
)
async def submit_proof(
    claim_id: int,

    file: UploadFile = File(
        ...,
    ),

    note: str | None = Form(
        default=None,
    ),

    current_user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(
        get_db
    ),
):
    return await submit_task_proof(
        db=db,
        user_id=current_user.id,
        claim_id=claim_id,
        file=file,
        note=note,
    )
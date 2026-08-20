from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.task_claim import (
    TaskClaimHistoryResponse,
    TaskClaimResponse,
    TaskProofResponse,
)
from app.services.task_claim_service import (
    claim_task,
    complete_task,
    get_task_claim,
    get_task_claim_history,
    submit_task_proof,
)


router = APIRouter(
    prefix="/tasks/claims",
    tags=["Task Claims"],
)


# ============================================================
# CURRENT USER
# ============================================================


def get_authenticated_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user:
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
        )

    return current_user


# ============================================================
# CLAIM TASK
# ============================================================


@router.post(
    "/{task_id}/claim",
    response_model=TaskClaimResponse,
)
def create_task_claim(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_authenticated_user
    ),
):
    """
    Claim a task.

    A successful claim creates a CLAIMED record and
    starts the task countdown.
    """

    return claim_task(
        db=db,
        user_id=current_user.id,
        task_id=task_id,
    )


# ============================================================
# GET CLAIM
# ============================================================


@router.get(
    "/{claim_id}",
    response_model=TaskClaimResponse,
)
def get_claim(
    claim_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_authenticated_user
    ),
):
    """
    Get a single task claim belonging to the
    authenticated user.
    """

    return get_task_claim(
        db=db,
        user_id=current_user.id,
        claim_id=claim_id,
    )


# ============================================================
# SUBMIT PROOF
# ============================================================


@router.post(
    "/{claim_id}/proof",
    response_model=TaskProofResponse,
)
def submit_proof(
    claim_id: int,

    proof: UploadFile = File(...),

    proof_type: str = Form(
        "IMAGE"
    ),

    note: str | None = Form(
        None
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_authenticated_user
    ),
):
    """
    Submit proof for a claimed task.

    The actual file-storage implementation should be
    connected here. For now, the endpoint validates the
    uploaded file and creates a temporary proof reference.
    """

    if not proof.filename:
        raise HTTPException(
            status_code=400,
            detail="A proof file is required.",
        )

    # --------------------------------------------------------
    # FILE TYPE VALIDATION
    # --------------------------------------------------------

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp",
        "video/mp4",
        "video/webm",
        "video/quicktime",
    }

    content_type = (
        proof.content_type or ""
    ).lower()

    if content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported proof file type. "
                "Use JPG, PNG, WEBP, MP4, WEBM, or MOV."
            ),
        )

    # --------------------------------------------------------
    # FILE SIZE
    # --------------------------------------------------------

    maximum_size = (
        10 * 1024 * 1024
        if content_type.startswith("image/")
        else 50 * 1024 * 1024
    )

    file_data = proof.file.read()

    if not file_data:
        raise HTTPException(
            status_code=400,
            detail="The uploaded proof file is empty.",
        )

    if len(file_data) > maximum_size:
        raise HTTPException(
            status_code=400,
            detail=(
                "The uploaded proof file is too large."
            ),
        )

    # --------------------------------------------------------
    # TEMPORARY PROOF REFERENCE
    # --------------------------------------------------------
    #
    # IMPORTANT:
    # Replace this with your actual storage service.
    #
    # Examples:
    #
    #   Supabase Storage
    #   Cloudinary
    #   S3
    #   Cloudflare R2
    #
    # Do NOT store the raw file inside the database.
    #

    proof_file_url = (
        f"uploaded://task-proofs/"
        f"{current_user.id}/"
        f"{claim_id}/"
        f"{proof.filename}"
    )

    # --------------------------------------------------------
    # SUBMIT CLAIM
    # --------------------------------------------------------

    claim = submit_task_proof(
        db=db,
        user_id=current_user.id,
        claim_id=claim_id,
        proof_file_url=proof_file_url,
        proof_type=proof_type,
        proof_note=note,
    )

    return {
        "message": (
            "Your proof has been submitted "
            "successfully and is awaiting review."
        ),
        "claim": claim,
    }


# ============================================================
# COMPLETE AUTOMATIC TASK
# ============================================================


@router.post(
    "/{claim_id}/complete",
    response_model=TaskClaimResponse,
)
def complete_claim(
    claim_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_authenticated_user
    ),
):
    """
    Complete a task that uses automatic verification.

    Proof-required tasks should use /proof instead.
    """

    return complete_task(
        db=db,
        user_id=current_user.id,
        claim_id=claim_id,
    )


# ============================================================
# TASK HISTORY
# ============================================================


@router.get(
    "/history/me",
    response_model=TaskClaimHistoryResponse,
)
def get_my_task_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_authenticated_user
    ),
):
    """
    Return the authenticated user's complete
    task claim history.
    """

    return get_task_claim_history(
        db=db,
        user_id=current_user.id,
    )
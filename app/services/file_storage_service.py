from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile


# ============================================================
# STORAGE
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIRECTORY = (
    BASE_DIR / "uploads" / "task-proofs"
)


# ============================================================
# ALLOWED FILE TYPES
# ============================================================

ALLOWED_IMAGE_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}

ALLOWED_VIDEO_TYPES = {
    "video/mp4",
    "video/webm",
    "video/quicktime",
}


# ============================================================
# FILE SIZE LIMITS
# ============================================================

MAX_IMAGE_SIZE = 10 * 1024 * 1024
MAX_VIDEO_SIZE = 50 * 1024 * 1024


# ============================================================
# SAVE TASK PROOF
# ============================================================

async def save_task_proof_file(
    file: UploadFile,
    user_id: int,
    claim_id: int,
):
    # --------------------------------------------------------
    # FILE TYPE
    # --------------------------------------------------------

    if not file.content_type:
        raise HTTPException(
            status_code=400,
            detail="File type could not be determined.",
        )

    content_type = file.content_type.lower()

    # --------------------------------------------------------
    # DETERMINE PROOF TYPE
    # --------------------------------------------------------

    if content_type in ALLOWED_IMAGE_TYPES:
        proof_type = "IMAGE"
        max_size = MAX_IMAGE_SIZE

    elif content_type in ALLOWED_VIDEO_TYPES:
        proof_type = "VIDEO"
        max_size = MAX_VIDEO_SIZE

    else:
        raise HTTPException(
            status_code=400,
            detail=(
                "Only JPG, PNG, WEBP images and "
                "MP4, WEBM, MOV videos are allowed."
            ),
        )

    # --------------------------------------------------------
    # READ FILE
    # --------------------------------------------------------

    contents = await file.read()

    file_size = len(contents)

    if file_size == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    if file_size > max_size:
        limit_mb = max_size // (
            1024 * 1024
        )

        raise HTTPException(
            status_code=413,
            detail=(
                f"{proof_type.title()} proof cannot "
                f"exceed {limit_mb} MB."
            ),
        )

    # --------------------------------------------------------
    # FILE EXTENSION
    # --------------------------------------------------------

    extension = ""

    if file.filename and "." in file.filename:
        extension = (
            file.filename
            .rsplit(".", 1)[1]
            .lower()
        )

    if not extension:
        extension = (
            "jpg"
            if proof_type == "IMAGE"
            else "mp4"
        )

    # --------------------------------------------------------
    # SAFE UNIQUE FILE NAME
    # --------------------------------------------------------

    filename = (
        f"{uuid4().hex}.{extension}"
    )

    # --------------------------------------------------------
    # USER DIRECTORY
    # --------------------------------------------------------

    user_directory = (
        UPLOAD_DIRECTORY / str(user_id)
    )

    user_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_path = (
        user_directory / filename
    )

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    file_path.write_bytes(contents)

    # --------------------------------------------------------
    # PUBLIC URL
    # --------------------------------------------------------

    file_url = (
        f"/uploads/task-proofs/"
        f"{user_id}/{filename}"
    )

    return {
        "proof_type": proof_type,
        "file_url": file_url,
        "file_name": file.filename,
        "mime_type": content_type,
        "file_size": file_size,
        "file_path": str(file_path),
    }
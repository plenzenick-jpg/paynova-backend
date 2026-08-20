from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile


# ============================================================
# CONFIGURATION
# ============================================================

PROOF_UPLOAD_DIRECTORY = Path("uploads/task_proofs")

MAX_IMAGE_SIZE = 10 * 1024 * 1024       # 10 MB
MAX_VIDEO_SIZE = 50 * 1024 * 1024       # 50 MB


ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}

ALLOWED_VIDEO_TYPES = {
    "video/mp4": ".mp4",
    "video/webm": ".webm",
    "video/quicktime": ".mov",
}


# ============================================================
# SAVE TASK PROOF
# ============================================================

async def save_task_proof(
    file: UploadFile,
) -> tuple[str, str]:
    """
    Validate and save an uploaded task proof.

    Returns:
        (file_url, file_type)
    """

    if not file:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "PROOF_FILE_REQUIRED",
                "message": "Please upload an image or video.",
            },
        )

    content_type = (
        file.content_type or ""
    ).lower().strip()

    # --------------------------------------------------------
    # DETERMINE FILE TYPE
    # --------------------------------------------------------

    if content_type in ALLOWED_IMAGE_TYPES:
        proof_type = "image"
        extension = ALLOWED_IMAGE_TYPES[content_type]
        max_size = MAX_IMAGE_SIZE

    elif content_type in ALLOWED_VIDEO_TYPES:
        proof_type = "video"
        extension = ALLOWED_VIDEO_TYPES[content_type]
        max_size = MAX_VIDEO_SIZE

    else:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "UNSUPPORTED_PROOF_TYPE",
                "message": (
                    "Only JPG, PNG, WEBP images and "
                    "MP4, WEBM or MOV videos are allowed."
                ),
            },
        )

    # --------------------------------------------------------
    # READ FILE
    # --------------------------------------------------------

    file_data = await file.read()

    if not file_data:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "EMPTY_PROOF_FILE",
                "message": "The uploaded file is empty.",
            },
        )

    # --------------------------------------------------------
    # CHECK SIZE
    # --------------------------------------------------------

    file_size = len(file_data)

    if file_size > max_size:
        limit_mb = max_size // (1024 * 1024)

        raise HTTPException(
            status_code=413,
            detail={
                "code": "PROOF_FILE_TOO_LARGE",
                "message": (
                    f"{proof_type.capitalize()} proof "
                    f"cannot exceed {limit_mb} MB."
                ),
                "maximum_size_mb": limit_mb,
            },
        )

    # --------------------------------------------------------
    # CREATE DIRECTORY
    # --------------------------------------------------------

    PROOF_UPLOAD_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    # --------------------------------------------------------
    # GENERATE SAFE FILE NAME
    # --------------------------------------------------------

    filename = (
        f"{uuid4().hex}"
        f"{extension}"
    )

    file_path = (
        PROOF_UPLOAD_DIRECTORY
        / filename
    )

    # --------------------------------------------------------
    # SAVE FILE
    # --------------------------------------------------------

    try:
        file_path.write_bytes(file_data)

    except OSError:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "PROOF_UPLOAD_FAILED",
                "message": (
                    "Unable to save the proof file."
                ),
            },
        )

    # --------------------------------------------------------
    # URL
    # --------------------------------------------------------

    file_url = (
        f"/uploads/task_proofs/{filename}"
    )

    return file_url, proof_type
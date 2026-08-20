import secrets
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.task_verification_token import TaskVerificationToken
from app.models.user import User


TOKEN_EXPIRY_MINUTES = 10


def create_task_verification_token(
    db: Session,
    user: User,
    task: Task,
    claim: TaskClaim,
):
    token = f"task_{secrets.token_urlsafe(32)}"

    verification_token = TaskVerificationToken(
        token=token,
        user_id=user.id,
        task_id=task.id,
        claim_id=claim.id,
        expires_at=datetime.utcnow()
        + timedelta(minutes=TOKEN_EXPIRY_MINUTES),
    )

    db.add(verification_token)
    db.commit()
    db.refresh(verification_token)

    return verification_token


def get_verification_token(
    db: Session,
    token: str,
):
    statement = (
        select(TaskVerificationToken)
        .where(
            TaskVerificationToken.token == token,
            TaskVerificationToken.expires_at > datetime.utcnow(),
            TaskVerificationToken.used_at.is_(None),
        )
    )

    return db.scalar(statement)
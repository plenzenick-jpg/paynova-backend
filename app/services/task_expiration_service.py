from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task_claim import TaskClaim


def expire_task_claims(
    db: Session,
) -> int:
    """
    Expire all CLAIMED task claims whose
    expiration time has passed.

    Returns the number of expired claims.
    """

    now = datetime.utcnow()

    claims = db.scalars(
        select(TaskClaim)
        .where(
            TaskClaim.status == "CLAIMED",
            TaskClaim.expires_at.is_not(None),
            TaskClaim.expires_at <= now,
        )
        .with_for_update()
    ).all()

    if not claims:
        return 0

    for claim in claims:

        claim.status = "EXPIRED"

        claim.reward_paid = False

    db.commit()

    return len(claims)
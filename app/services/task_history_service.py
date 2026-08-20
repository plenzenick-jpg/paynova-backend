from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_claim import TaskClaim
from app.models.task_proof import TaskProof


def get_task_history(
    db: Session,
    user_id: int,
):
    statement = (
        select(
            TaskClaim,
            Task,
            TaskProof,
        )
        .join(
            Task,
            Task.id == TaskClaim.task_id,
        )
        .outerjoin(
            TaskProof,
            TaskProof.claim_id == TaskClaim.id,
        )
        .where(
            TaskClaim.user_id == user_id,
        )
        .order_by(
            TaskClaim.created_at.desc(),
        )
    )

    results = db.execute(
        statement
    ).all()

    items = []

    for claim, task, proof in results:

        items.append(
            {
                "claim_id": claim.id,

                "task_id": task.id,

                "task_title": task.title,

                "category": task.category,

                "reward": claim.reward,

                "status": claim.status,

                "reward_paid": claim.reward_paid,

                "claimed_at": claim.claimed_at,

                "expires_at": claim.expires_at,

                "proof_submitted_at": (
                    claim.proof_submitted_at
                ),

                "completed_at": (
                    claim.completed_at
                ),

                "reviewed_at": (
                    claim.reviewed_at
                    if proof is None
                    else (
                        proof.reviewed_at
                    )
                ),

                "rejection_reason": (
                    claim.rejection_reason
                    if claim.rejection_reason
                    else (
                        proof.rejection_reason
                        if proof
                        else None
                    )
                ),

                "proof_type": (
                    proof.proof_type
                    if proof
                    else None
                ),

                "proof_url": (
                    proof.file_url
                    if proof
                    else None
                ),
            }
        )

    return items
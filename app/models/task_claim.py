from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TaskClaim(Base):
    __tablename__ = "task_claims"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "task_id",
            name="uq_task_claim_user_task",
        ),
    )

    # =========================================================
    # PRIMARY KEY
    # =========================================================

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # =========================================================
    # USER
    # =========================================================

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    # =========================================================
    # TASK
    # =========================================================

    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id"),
        nullable=False,
        index=True,
    )

    # =========================================================
    # STATUS
    # =========================================================

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="CLAIMED",
        index=True,
    )

    # CLAIMED
    # SUBMITTED
    # COMPLETED
    # REJECTED
    # EXPIRED

    # =========================================================
    # REWARD
    # =========================================================

    reward: Mapped[float] = mapped_column(
        Numeric(15, 2),
        nullable=False,
    )

    reward_paid: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    # =========================================================
    # CLAIM TIME
    # =========================================================

    claimed_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    # =========================================================
    # PROOF
    # =========================================================

    proof_file_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    proof_type: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    proof_note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    proof_submitted_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    # =========================================================
    # COMPLETION
    # =========================================================

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    # =========================================================
    # ADMIN REVIEW
    # =========================================================

    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    rejection_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # =========================================================
    # TIMESTAMP
    # =========================================================

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
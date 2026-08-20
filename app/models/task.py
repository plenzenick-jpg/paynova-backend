from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Task(Base):
    __tablename__ = "tasks"

    # =========================================================
    # PRIMARY KEY
    # =========================================================

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # =========================================================
    # BASIC INFORMATION
    # =========================================================

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    tier: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    access_price: Mapped[float] = mapped_column(
        Numeric(15, 2),
        nullable=False,
    )

    reward: Mapped[float] = mapped_column(
        Numeric(15, 2),
        nullable=False,
    )

    # =========================================================
    # VERIFICATION
    # =========================================================

    verification_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="PROOF",
    )

    proof_required: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    proof_instructions: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    verification_target: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # =========================================================
    # TASK INFORMATION
    # =========================================================

    task_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    instructions: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # =========================================================
    # STATUS
    # =========================================================

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
    )

    # =========================================================
    # AVAILABILITY
    # =========================================================

    max_completions: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    completion_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    # =========================================================
    # CLAIM SETTINGS
    # =========================================================

    claim_duration_minutes: Mapped[int] = mapped_column(
        Integer,
        default=60,
        nullable=False,
    )

    allow_repeat: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    # =========================================================
    # TIMESTAMP
    # =========================================================

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )
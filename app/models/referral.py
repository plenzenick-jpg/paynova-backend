from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Referral(Base):
    __tablename__ = "referrals"

    __table_args__ = (
        UniqueConstraint(
            "referred_user_id",
            name="uq_referral_referred_user",
        ),
    )

    # =========================================================
    # ID
    # =========================================================

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # =========================================================
    # REFERRER
    # =========================================================

    referrer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    # =========================================================
    # REFERRED USER
    # =========================================================

    referred_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    # =========================================================
    # REFERRAL CODE USED
    # =========================================================

    referral_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    # =========================================================
    # STATUS
    # =========================================================

    # PENDING
    # QUALIFIED
    # REWARDED
    # CANCELLED
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="PENDING",
        index=True,
    )

    # =========================================================
    # QUALIFYING PURCHASE
    # =========================================================

    qualifying_purchase_id: Mapped[int | None] = mapped_column(
        ForeignKey("user_task_access.id"),
        nullable=True,
        index=True,
    )

    qualifying_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(15, 2),
        nullable=True,
    )

    # =========================================================
    # REWARD
    # =========================================================

    reward_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False,
        default=Decimal("0.00"),
    )

    reward_paid: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    reward_transaction_reference: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )

    # =========================================================
    # TIMESTAMPS
    # =========================================================

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    qualified_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    rewarded_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )
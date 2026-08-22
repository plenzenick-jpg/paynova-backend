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


class SystemSettings(Base):
    __tablename__ = "system_settings"

    # =========================================================
    # PRIMARY KEY
    # =========================================================

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # =========================================================
    # GENERAL APP SETTINGS
    # =========================================================

    site_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        default="PayNova",
    )

    support_email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    support_phone: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    # =========================================================
    # MAINTENANCE
    # =========================================================

    maintenance: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    maintenance_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # =========================================================
    # USER ACCESS
    # =========================================================

    registration_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    email_verification_required: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    # =========================================================
    # DEPOSITS
    # =========================================================

    deposits_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    deposit_account_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    deposit_bank_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    deposit_account_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    deposit_account_number: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    minimum_deposit: Mapped[float] = mapped_column(
        Numeric(15, 2),
        nullable=False,
        default=100.00,
    )

    # =========================================================
    # WITHDRAWALS
    # =========================================================

    withdrawals_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    minimum_withdrawal: Mapped[float] = mapped_column(
        Numeric(15, 2),
        nullable=False,
        default=7500.00,
    )

    # =========================================================
    # INVESTMENTS
    # =========================================================

    investments_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    # =========================================================
    # TASK WALLET
    # =========================================================

    tasks_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    # =========================================================
    # REFERRALS
    # =========================================================

    referrals_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    # =========================================================
    # SIGNUP BONUS
    # =========================================================

    signup_bonus_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    signup_bonus_amount: Mapped[float] = mapped_column(
        Numeric(15, 2),
        nullable=False,
        default=500.00,
    )

    # =========================================================
    # AUDIT
    # =========================================================

    updated_by: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # =========================================================
    # TIMESTAMPS
    # =========================================================

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )
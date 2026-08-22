from logging.config import fileConfig

from sqlalchemy import create_engine
from sqlalchemy import pool

from alembic import context

from app.core.database import Base
from app.core.config import settings


# ============================================================
# IMPORT ALL SQLALCHEMY MODELS
# ============================================================

from app.models.user import User
from app.models.wallet import Wallet
from app.models.transaction import Transaction

from app.models.deposit import Deposit
from app.models.withdrawal import Withdrawal
from app.models.withdrawal_account import WithdrawalAccount

from app.models.password_reset_token import PasswordResetToken
from app.models.email_change_token import EmailChangeToken

from app.models.notification import Notification
from app.models.system_setting import SystemSettings

from app.models.referral import Referral

from app.models.task import Task
from app.models.task_access import TaskAccess
from app.models.task_access_plan import TaskAccessPlan
from app.models.user_task_access import UserTaskAccess
from app.models.task_claim import TaskClaim
from app.models.task_proof import TaskProof
from app.models.task_verification_token import TaskVerificationToken
from app.models.task_visit import TaskVisit

from app.models.telegram_connection import TelegramConnectionToken

from app.models.investment_plan import InvestmentPlan
from app.models.investment import Investment
from app.models.investment_payout import InvestmentPayout


# ============================================================
# ALEMBIC CONFIGURATION
# ============================================================

config = context.config


if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# ============================================================
# TARGET METADATA
# ============================================================

target_metadata = Base.metadata


# ============================================================
# OFFLINE MIGRATIONS
# ============================================================

def run_migrations_offline() -> None:
    """Run migrations in offline mode."""

    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={
            "paramstyle": "named"
        },
    )

    with context.begin_transaction():
        context.run_migrations()


# ============================================================
# ONLINE MIGRATIONS
# ============================================================

def run_migrations_online() -> None:
    """Run migrations in online mode."""

    connectable = create_engine(
        settings.database_url,
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


# ============================================================
# RUN
# ============================================================

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
import asyncio
from contextlib import asynccontextmanager


from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from fastapi.staticfiles import StaticFiles
from app.core.database import engine
from app.core.middleware import maintenance_middleware
from app.models.user import User
from app.models.wallet import Wallet
from app.models.transaction import Transaction
from app.routers.admin_users import (
    router as admin_users_router,
)
from app.routers.investment_plans import router as investment_plans_router
from app.routers.withdrawal_accounts import router as withdrawal_account_router
from app.routers.task_proofs import (
    router as task_proofs_router,
)
from app.routers.admin_transactions import (
    router as admin_transactions_router,
)
from app.routers.notifications import (
    router as notifications_router,
)

from app.routers.admin_task_access import (
    router as admin_task_access_router,
)
from app.routers.referrals import (
    router as referrals_router,
)
from app.routers.admin_statistics import (
    router as admin_statistics_router,
)
from app.routers.admin_settings import router as admin_settings_router
from app.routers.support import router as support_router
from app.routers.admin_support import router as admin_support_router

from app.routers.admin_task_proofs import router as admin_task_proofs_router
from app.routers.settings import router as settings_router
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.admin import router as admin_router
from app.routers.wallet import router as wallet_router
from app.routers.transactions import router as transactions_router
from app.routers.task_access import router as task_access_router
from app.routers.admin_tasks import router as admin_tasks_router
from app.routers.tasks import router as tasks_router
from app.routers.task_claims import router as task_claims_router
from app.routers.telegram import router as telegram_router
from app.routers.withdrawals import router as withdrawals_router
from app.routers.admin_withdrawals import router as admin_withdrawals_router
from app.routers.task_verification import router as task_verification_router
from app.routers.admin_wallet import router as admin_wallet_router
from app.routers.investments import router as investments_router
from app.routers.deposits import router as deposits_router
from app.services.investment_scheduler import (
    start_investment_scheduler,
    stop_investment_scheduler,
)
from app.routers.notifications import router as notifications_router
from app.services.system_settings_service import (
    initialize_default_settings,
)
from app.services.owner_service import ensure_owner_account
from app.routers.admin_referrals import (
    router as admin_referrals_router,
)
from app.routers.admin_investments import (
    router as admin_investments_router,
)
from app.routers.admin_deposits import router as admin_deposits_router
from app.workers.investment_worker import investment_worker
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.routers.admin_deposit_account import (
    router as admin_deposit_account_router,
)
from app.core.exceptions import PayNovaException
from app.core.error_handlers import (
    paynova_exception_handler,
    validation_exception_handler,
    integrity_error_handler,
    sqlalchemy_error_handler,
    general_exception_handler,
)
from app.core.database import SessionLocal
from app.core.task_scheduler import (
    start_task_scheduler,
    stop_task_scheduler,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Start PayNova background services.
    """

    # =========================================================
    # START INVESTMENT SCHEDULER
    # =========================================================

    start_investment_scheduler()

    print(
        "Investment scheduler started."
    )

    # =========================================================
    # START TASK EXPIRATION SCHEDULER
    # =========================================================

    start_task_scheduler()

    print(
        "Task expiration scheduler started."
    )

    # =========================================================
    # START INVESTMENT WORKER
    # =========================================================

    investment_task = asyncio.create_task(
        investment_worker()
    )

    print(
        "Investment payout worker started."
    )

    try:
        with SessionLocal() as db:
            # =====================================================
            # INITIALIZE DEFAULT SETTINGS
            # =====================================================

            initialize_default_settings(
                db=db,
            )
            ensure_owner_account(db)
        yield

    finally:

        # =====================================================
        # STOP INVESTMENT WORKER
        # =====================================================

        investment_task.cancel()

        try:
            await investment_task

        except asyncio.CancelledError:
            pass

        print(
            "Investment payout worker stopped."
        )

        # =====================================================
        # STOP TASK EXPIRATION SCHEDULER
        # =====================================================

        stop_task_scheduler()

        print(
            "Task expiration scheduler stopped."
        )

        # =====================================================
        # STOP INVESTMENT SCHEDULER
        # =====================================================

        stop_investment_scheduler()

        print(
            "Investment scheduler stopped."
        )

app = FastAPI(
    title="PayNova API",
    description="Backend API for the PayNova platform",
    version="1.0.0",
    lifespan=lifespan,
)

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOADS_DIRECTORY = (
    BASE_DIR / "uploads"
)

UPLOADS_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True,
)

app.mount(
    "/uploads",
    StaticFiles(
        directory=str(UPLOADS_DIRECTORY)
    ),
    name="uploads",
)
# =========================================================
# ERROR HANDLERS
# =========================================================

app.add_exception_handler(
    PayNovaException,
    paynova_exception_handler,
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.add_exception_handler(
    IntegrityError,
    integrity_error_handler,
)

app.add_exception_handler(
    SQLAlchemyError,
    sqlalchemy_error_handler,
)

app.add_exception_handler(
    Exception,
    general_exception_handler,
)
# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://paynova-app.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# DATABASE
# =========================================================



# =========================================================
# ROUTERS
# =========================================================

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(admin_router)
app.include_router(wallet_router)
app.include_router(deposits_router)
app.include_router(transactions_router)

app.include_router(task_access_router)
app.include_router(admin_tasks_router)
app.include_router(tasks_router)
app.include_router(task_claims_router)

app.include_router(telegram_router)

app.include_router(withdrawals_router)
app.include_router(admin_withdrawals_router)
app.include_router(admin_wallet_router)
app.include_router(admin_deposits_router)

app.include_router(investments_router)
app.include_router(task_verification_router)
app.include_router(settings_router)
app.include_router(admin_task_proofs_router)
app.include_router(
    admin_task_access_router,
)
app.include_router(admin_settings_router)
app.include_router(
    notifications_router,
    prefix="/api",
)
app.include_router(support_router)
app.include_router(admin_support_router)
app.include_router(
    task_proofs_router,
)
app.include_router(
    admin_deposit_account_router
)
app.include_router(
    referrals_router,
)
app.include_router(notifications_router)
app.include_router(
    admin_users_router,
)
app.include_router(
    admin_transactions_router,
)
app.include_router(
    admin_investments_router,
)
app.include_router(
    admin_referrals_router,
)
app.include_router(
    admin_statistics_router,
)
app.include_router(withdrawal_account_router)
app.include_router(
    investment_plans_router
)
# =====================()====================================
# BASIC ROUTES
# =========================================================

@app.get("/")
async def root():
    return {
        "name": "PayNova",
        "status": "online",
        "version": "1.0.0",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
    }


@app.get("/database-health")
async def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "status": "healthy",
        }

    except Exception as error:
        return {
            "database": "disconnected",
            "status": "error",
            "message": str(error),
        }
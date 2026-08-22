from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.deposit import (
    DepositAccountResponse,
    DepositConfirmRequest,
    DepositCreateRequest,
    DepositResponse,
)

from app.services.deposit_service import (
    get_deposit_account,
    create_deposit,
    confirm_deposit,
    get_user_deposits,
    get_user_deposit,
)

from app.services.admin_alert_service import (
    send_admin_deposit_alert,
)


router = APIRouter(
    prefix="/deposits",
    tags=["Deposits"],
)


# ============================================================
# DEPOSIT ACCOUNT
# ============================================================

@router.get(
    "/account",
    response_model=DepositAccountResponse,
)
def get_deposit_account_for_user(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    """
    Return the currently active deposit account
    configured by the administrator.
    """

    account = get_deposit_account(
        db=db,
    )

    if account is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "Deposit account is currently "
                "unavailable. Please try again later."
            ),
        )

    return account


# ============================================================
# SAFE ADMIN DEPOSIT ALERT
# ============================================================

def _send_deposit_alert_safely(
    user_id: int,
    user_email: str,
    amount,
    deposit_reference: str,
):
    """
    Send the admin deposit notification without allowing
    email failure to affect the deposit request.
    """

    try:
        send_admin_deposit_alert(
            user_id=user_id,
            user_email=user_email,
            amount=amount,
            deposit_reference=deposit_reference,
        )

    except Exception:
        # Email is non-critical.
        pass


# ============================================================
# CREATE DEPOSIT
# ============================================================

@router.post(
    "/",
    response_model=DepositResponse,
)
def create_deposit_endpoint(
    data: DepositCreateRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    """
    Create a new pending deposit request.

    The deposit is committed first.

    The administrative email is then sent in the background.
    """

    deposit = create_deposit(
        db=db,
        user_id=current_user.id,
        amount=data.amount,
    )

    # --------------------------------------------------------
    # ADMIN EMAIL
    # --------------------------------------------------------

    background_tasks.add_task(
        _send_deposit_alert_safely,
        current_user.id,
        current_user.email,
        deposit.amount,
        deposit.reference,
    )

    return deposit


# ============================================================
# CONFIRM PAYMENT
# ============================================================

@router.post(
    "/{deposit_id}/confirm",
    response_model=DepositResponse,
)
def confirm_deposit_endpoint(
    deposit_id: int,
    data: DepositConfirmRequest,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    """
    Tell PayNova that the user has made the transfer.

    This does NOT approve the deposit
    or credit the wallet.
    """

    return confirm_deposit(
        db=db,
        user_id=current_user.id,
        deposit_id=deposit_id,
        payment_reference=data.payment_reference,
    )


# ============================================================
# MY DEPOSITS
# ============================================================

@router.get(
    "/",
    response_model=list[DepositResponse],
)
def get_my_deposits(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return get_user_deposits(
        db=db,
        user_id=current_user.id,
    )


# ============================================================
# SINGLE DEPOSIT
# ============================================================

@router.get(
    "/{deposit_id}",
    response_model=DepositResponse,
)
def get_my_deposit(
    deposit_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return get_user_deposit(
        db=db,
        user_id=current_user.id,
        deposit_id=deposit_id,
    )
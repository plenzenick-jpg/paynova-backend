from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.withdrawal import (
    WithdrawalCreateRequest,
    WithdrawalResponse,
)

from app.services.withdrawal_service import (
    create_withdrawal,
    get_user_withdrawals,
    get_user_withdrawal,
)

from app.services.admin_alert_service import (
    send_admin_withdrawal_alert,
)


router = APIRouter(
    prefix="/withdrawals",
    tags=["Withdrawals"],
)


# ============================================================
# SAFE ADMIN EMAIL HELPER
# ============================================================

def _send_new_withdrawal_alert_safely(
    user_id: int,
    user_email: str,
    amount,
    withdrawal_reference: str,
):
    """
    Send the new withdrawal admin alert without allowing
    email delivery failures to affect the withdrawal request.
    """

    try:
        send_admin_withdrawal_alert(
            user_id=user_id,
            user_email=user_email,
            amount=amount,
            withdrawal_reference=withdrawal_reference,
        )

    except Exception:
        # ----------------------------------------------------
        # EMAIL FAILURE MUST NEVER BREAK THE WITHDRAWAL
        # ----------------------------------------------------

        pass


# ============================================================
# CREATE WITHDRAWAL
# ============================================================

@router.post(
    "/",
    response_model=WithdrawalResponse,
)
def create_withdrawal_endpoint(
    data: WithdrawalCreateRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    """
    Create a new withdrawal request.

    The withdrawal is first committed to the database.

    After successful creation, an administrative email
    notification is scheduled in the background.

    Email delivery does NOT block the API response.
    """

    # --------------------------------------------------------
    # CREATE WITHDRAWAL
    # --------------------------------------------------------

    withdrawal = create_withdrawal(
        db=db,
        user_id=current_user.id,
        amount=data.amount,
        balance_type=data.balance_type.value,
    )

    # --------------------------------------------------------
    # ADMIN NEW WITHDRAWAL ALERT
    # --------------------------------------------------------
    #
    # The withdrawal has already been successfully committed.
    #
    # BackgroundTasks ensures:
    #
    #   withdrawal creation
    #       ↓
    #   API response
    #       ↓
    #   admin email
    #
    # Resend/email problems therefore cannot make the user's
    # withdrawal request fail.
    # --------------------------------------------------------

    if current_user.email:
        background_tasks.add_task(
            _send_new_withdrawal_alert_safely,
            current_user.id,
            current_user.email,
            withdrawal.amount,
            withdrawal.reference,
        )

    # --------------------------------------------------------
    # RETURN WITHDRAWAL
    # --------------------------------------------------------

    return withdrawal


# ============================================================
# MY WITHDRAWALS
# ============================================================

@router.get(
    "/",
    response_model=list[WithdrawalResponse],
)
def get_my_withdrawals(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    """
    Return all withdrawals belonging to the
    currently authenticated user.
    """

    return get_user_withdrawals(
        db=db,
        user_id=current_user.id,
    )


# ============================================================
# SINGLE WITHDRAWAL
# ============================================================

@router.get(
    "/{withdrawal_id}",
    response_model=WithdrawalResponse,
)
def get_my_withdrawal(
    withdrawal_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    """
    Return one withdrawal belonging to the
    currently authenticated user.
    """

    return get_user_withdrawal(
        db=db,
        user_id=current_user.id,
        withdrawal_id=withdrawal_id,
    )
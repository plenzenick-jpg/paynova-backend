from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Request,
    status,
)
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    UserResponse,
)

from app.services.auth_service import (
    authenticate_user,
    create_user,
    get_user_by_email,
)

from app.services.admin_alert_service import (
    send_admin_new_user_alert,
    send_admin_new_signin_alert,
)

from app.schemas.password_reset import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
)

from app.services.password_reset_service import (
    request_password_reset,
    reset_password,
    change_password,
)

from app.schemas.change_password import (
    ChangePasswordRequest,
    ChangePasswordResponse,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


# ============================================================
# REGISTER
# ============================================================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: RegisterRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    # --------------------------------------------------------
    # CHECK EXISTING USER
    # --------------------------------------------------------

    existing_user = get_user_by_email(
        db=db,
        email=data.email,
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "An account with this email "
                "already exists."
            ),
        )

    # --------------------------------------------------------
    # CREATE USER
    # --------------------------------------------------------

    try:
        user = create_user(
            db=db,
            email=data.email,
            password=data.password,
            first_name=data.first_name,
            last_name=data.last_name,
            referral_code=data.referral_code,
        )

        # ----------------------------------------------------
        # COMMIT REGISTRATION
        # ----------------------------------------------------

        db.commit()

        # ----------------------------------------------------
        # REFRESH USER
        # ----------------------------------------------------

        db.refresh(user)

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # ADMIN NEW USER ALERT
    # --------------------------------------------------------
    #
    # The database transaction has already succeeded.
    #
    # The email is therefore sent only after successful
    # registration.
    #
    # BackgroundTasks prevents email delivery from delaying
    # the registration response.
    # --------------------------------------------------------

    background_tasks.add_task(
        _send_new_user_alert_safely,
        user.id,
        user.email,
        user.first_name,
        user.last_name,
    )

    # --------------------------------------------------------
    # RETURN USER
    # --------------------------------------------------------

    return user


# ============================================================
# SAFE BACKGROUND EMAIL HELPERS
# ============================================================

def _send_new_user_alert_safely(
    user_id: int,
    user_email: str,
    first_name: str,
    last_name: str,
):
    """
    Send the admin new-user alert safely.

    Email delivery must never cause the registration request
    to fail.
    """

    try:
        send_admin_new_user_alert(
            user_id=user_id,
            user_email=user_email,
            first_name=first_name,
            last_name=last_name,
        )

    except Exception:
        # ----------------------------------------------------
        # EMAIL IS NON-CRITICAL
        # ----------------------------------------------------
        #
        # The admin_alert_service is responsible for logging
        # its own delivery errors.
        #
        # Never allow an email failure to affect registration.
        # ----------------------------------------------------

        return


def _send_new_signin_alert_safely(
    user_id: int,
    user_email: str,
    first_name: str,
    last_name: str,
    ip_address: str | None,
):
    """
    Send the admin sign-in alert safely.

    Email delivery must never cause the login request
    to fail.
    """

    try:
        send_admin_new_signin_alert(
            user_id=user_id,
            user_email=user_email,
            first_name=first_name,
            last_name=last_name,
            ip_address=ip_address,
        )

    except Exception:
        # ----------------------------------------------------
        # EMAIL IS NON-CRITICAL
        # ----------------------------------------------------

        return


# ============================================================
# LOGIN
# ============================================================

@router.post("/login")
def login(
    request: Request,
    data: LoginRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    # --------------------------------------------------------
    # AUTHENTICATE USER
    # --------------------------------------------------------

    user = authenticate_user(
        db=db,
        email=data.email,
        password=data.password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    # --------------------------------------------------------
    # GET CLIENT IP
    # --------------------------------------------------------

    client_ip = None

    if request.client:
        client_ip = request.client.host

    # --------------------------------------------------------
    # CREATE ACCESS TOKEN
    # --------------------------------------------------------

    access_token = create_access_token(
        user_id=user.id,
        role=user.role,
        secret=settings.jwt_secret,
        token_version=user.token_version,
    )

    # --------------------------------------------------------
    # ADMIN SIGN-IN ALERT
    # --------------------------------------------------------
    #
    # Send this in the background so authentication remains
    # fast even if Resend is slow or temporarily unavailable.
    # --------------------------------------------------------

    background_tasks.add_task(
        _send_new_signin_alert_safely,
        user.id,
        user.email,
        user.first_name,
        user.last_name,
        client_ip,
    )

    # --------------------------------------------------------
    # RETURN LOGIN RESPONSE
    # --------------------------------------------------------

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
        },
    }


# ============================================================
# FORGOT PASSWORD
# ============================================================

@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
)
def forgot_password(
    data: ForgotPasswordRequest,
    db: Session = Depends(get_db),
):
    request_password_reset(
        db=db,
        email=data.email,
    )

    return {
        "message": (
            "If an account exists with this email, "
            "a password reset message has been sent."
        ),
    }


# ============================================================
# RESET PASSWORD
# ============================================================

@router.post(
    "/reset-password",
    response_model=ResetPasswordResponse,
)
def reset_password_endpoint(
    data: ResetPasswordRequest,
    db: Session = Depends(get_db),
):
    reset_password(
        db=db,
        token=data.token,
        new_password=data.new_password,
        confirm_password=data.confirm_password,
    )

    return {
        "message": "Password reset successfully.",
    }


# ============================================================
# CHANGE PASSWORD
# ============================================================

@router.post(
    "/change-password",
    response_model=ChangePasswordResponse,
)
def change_password_endpoint(
    data: ChangePasswordRequest,
    current_user: User = Depends(
        get_current_user,
    ),
    db: Session = Depends(get_db),
):
    change_password(
        db=db,
        user=current_user,
        current_password=data.current_password,
        new_password=data.new_password,
        confirm_password=data.confirm_password,
    )

    return {
        "message": "Password changed successfully.",
    }
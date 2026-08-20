import bcrypt
import jwt

from datetime import datetime, timedelta, timezone


JWT_ALGORITHM = "HS256"

# Maximum password length accepted by the application.
# bcrypt only uses the first 72 bytes.
MAX_PASSWORD_BYTES = 72


# ============================================================
# PASSWORD HASHING
# ============================================================

def hash_password(
    password: str,
) -> str:
    if not isinstance(password, str):
        raise ValueError(
            "Password must be a string."
        )

    password_bytes = password.encode(
        "utf-8"
    )

    if len(password_bytes) > MAX_PASSWORD_BYTES:
        raise ValueError(
            "Password is too long."
        )

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt(),
    )

    return hashed.decode(
        "utf-8"
    )


# ============================================================
# PASSWORD VERIFICATION
# ============================================================

def verify_password(
    password: str,
    password_hash: str,
) -> bool:
    if not isinstance(password, str):
        return False

    if not isinstance(password_hash, str):
        return False

    password_bytes = password.encode(
        "utf-8"
    )

    if len(password_bytes) > MAX_PASSWORD_BYTES:
        return False

    hash_bytes = password_hash.encode(
        "utf-8"
    )

    try:
        return bcrypt.checkpw(
            password_bytes,
            hash_bytes,
        )

    except (ValueError, TypeError):
        return False


# ============================================================
# CREATE ACCESS TOKEN
# ============================================================

def create_access_token(
    user_id: int,
    role: str,
    secret: str,
    expires_minutes: int = 60,
    token_version: int = 0,
) -> str:

    if not secret:
        raise ValueError(
            "JWT secret is not configured."
        )

    if expires_minutes <= 0:
        raise ValueError(
            "Token expiration must be greater than zero."
        )

    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(
            minutes=expires_minutes
        )
    )

    payload = {
        "sub": str(user_id),
        "role": role,
        "token_version": int(
            token_version
        ),
        "iat": datetime.now(
            timezone.utc
        ),
        "exp": expires_at,
    }

    return jwt.encode(
        payload,
        secret,
        algorithm=JWT_ALGORITHM,
    )


# ============================================================
# DECODE ACCESS TOKEN
# ============================================================

def decode_access_token(
    token: str,
    secret: str,
):
    if not token:
        raise ValueError(
            "Authentication token is required."
        )

    if not secret:
        raise ValueError(
            "JWT secret is not configured."
        )

    return jwt.decode(
        token,
        secret,
        algorithms=[
            JWT_ALGORITHM
        ],
        options={
            "require": [
                "sub",
                "role",
                "token_version",
                "iat",
                "exp",
            ],
        },
    )
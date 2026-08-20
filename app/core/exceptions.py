from typing import Any


class PayNovaException(Exception):
    """
    Base exception for expected PayNova application errors.
    """

    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR",
        status_code: int = 400,
        details: Any = None,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details

        super().__init__(message)


class AuthenticationError(PayNovaException):
    def __init__(
        self,
        message: str = "Authentication failed.",
        code: str = "AUTHENTICATION_ERROR",
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=401,
        )


class AuthorizationError(PayNovaException):
    def __init__(
        self,
        message: str = "You do not have permission to perform this action.",
        code: str = "FORBIDDEN",
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=403,
        )


class NotFoundError(PayNovaException):
    def __init__(
        self,
        message: str = "The requested resource was not found.",
        code: str = "NOT_FOUND",
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=404,
        )


class ConflictError(PayNovaException):
    def __init__(
        self,
        message: str = "The requested operation conflicts with existing data.",
        code: str = "CONFLICT",
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=409,
        )


class ValidationError(PayNovaException):
    def __init__(
        self,
        message: str = "The provided data is invalid.",
        code: str = "VALIDATION_ERROR",
        details: Any = None,
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=422,
            details=details,
        )


class InsufficientBalanceError(PayNovaException):
    def __init__(
        self,
        message: str = "Insufficient wallet balance.",
        details: Any = None,
    ):
        super().__init__(
            message=message,
            code="INSUFFICIENT_BALANCE",
            status_code=400,
            details=details,
        )
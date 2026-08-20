from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.database import SessionLocal
from app.services.maintenance_service import is_maintenance_mode


# Routes that remain accessible during maintenance.
MAINTENANCE_ALLOWED_PATHS = {
    "/",
    "/health",
    "/database-health",
}


async def maintenance_middleware(
    request: Request,
    call_next,
):
    path = request.url.path

    if path in MAINTENANCE_ALLOWED_PATHS:
        return await call_next(request)

    db = SessionLocal()

    try:
        maintenance_enabled = is_maintenance_mode(db)

    finally:
        db.close()

    if maintenance_enabled:
        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "error": {
                    "code": "MAINTENANCE_MODE",
                    "message": (
                        "PayNova is currently undergoing "
                        "maintenance. Please try again later."
                    ),
                },
            },
        )

    return await call_next(request)
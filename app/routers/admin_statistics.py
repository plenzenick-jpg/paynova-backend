from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.models.user import User

from app.services.admin_statistics_service import (
    get_admin_statistics,
)


router = APIRouter(
    prefix="/admin/statistics",
    tags=["Admin Statistics"],
)


@router.get("/")
def admin_statistics(
    current_user: User = Depends(
        get_current_admin
    ),
    db: Session = Depends(get_db),
):
    return get_admin_statistics(
        db=db,
    )
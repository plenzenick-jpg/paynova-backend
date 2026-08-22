from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_admin

from app.models.user import User

from app.schemas.admin_task import (
    AdminTaskCreateRequest,
    AdminTaskResponse,
    AdminTaskStatusRequest,
    AdminTaskUpdateRequest,
)

from app.services.admin_task_service import (
    create_admin_task,
    get_admin_task,
    get_all_admin_tasks,
    set_admin_task_status,
    update_admin_task,
)


router = APIRouter(
    prefix="/admin/tasks",
    tags=["Admin - Tasks"],
)


# ============================================================
# GET ALL TASKS
# ============================================================

@router.get(
    "",
    response_model=list[AdminTaskResponse],
)
def admin_get_tasks(
    db: Session = Depends(get_db),
    current_admin: User = Depends(
        get_current_admin
    ),
):
    return get_all_admin_tasks(db)


# ============================================================
# GET SINGLE TASK
# ============================================================

@router.get(
    "/{task_id}",
    response_model=AdminTaskResponse,
)
def admin_get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(
        get_current_admin
    ),
):
    return get_admin_task(
        db=db,
        task_id=task_id,
    )


# ============================================================
# CREATE TASK
# ============================================================

@router.post(
    "",
    response_model=AdminTaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def admin_create_task(
    data: AdminTaskCreateRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(
        get_current_admin
    ),
):
    return create_admin_task(
        db=db,
        data=data,
    )


# ============================================================
# UPDATE TASK
# ============================================================

@router.patch(
    "/{task_id}",
    response_model=AdminTaskResponse,
)
def admin_update_task(
    task_id: int,
    data: AdminTaskUpdateRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(
        get_current_admin
    ),
):
    return update_admin_task(
        db=db,
        task_id=task_id,
        data=data,
    )


# ============================================================
# ACTIVATE / DEACTIVATE TASK
# ============================================================

@router.patch(
    "/{task_id}/status",
    response_model=AdminTaskResponse,
)
def admin_update_task_status(
    task_id: int,
    data: AdminTaskStatusRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(
        get_current_admin
    ),
):
    return set_admin_task_status(
        db=db,
        task_id=task_id,
        is_active=data.is_active,
    )
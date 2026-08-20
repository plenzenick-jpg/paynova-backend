from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task_access_plan import TaskAccessPlan

from app.schemas.task_access_plan import (
    TaskAccessPlanCreate,
    TaskAccessPlanUpdate,
)


MIN_TASK_ACCESS_PRICE = 750


# ============================================================
# GET ALL PLANS
# ============================================================

def get_all_task_access_plans(
    db: Session,
):
    return db.scalars(
        select(TaskAccessPlan)
        .order_by(
            TaskAccessPlan.price.asc()
        )
    ).all()


# ============================================================
# GET SINGLE PLAN
# ============================================================

def get_task_access_plan(
    db: Session,
    plan_id: int,
):
    plan = db.get(
        TaskAccessPlan,
        plan_id,
    )

    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Task access plan not found.",
        )

    return plan


# ============================================================
# CREATE PLAN
# ============================================================

def create_task_access_plan(
    db: Session,
    data: TaskAccessPlanCreate,
):

    if data.price < MIN_TASK_ACCESS_PRICE:
        raise HTTPException(
            status_code=400,
            detail=(
                "Task access plan price "
                "cannot be below ₦750."
            ),
        )

    plan = TaskAccessPlan(
        name=data.name.strip(),
        description=(
            data.description.strip()
            if data.description
            else None
        ),
        price=data.price,
        duration_days=data.duration_days,
        is_active=True,
    )

    db.add(plan)
    db.commit()

    db.refresh(plan)

    return plan


# ============================================================
# UPDATE PLAN
# ============================================================

def update_task_access_plan(
    db: Session,
    plan_id: int,
    data: TaskAccessPlanUpdate,
):

    plan = get_task_access_plan(
        db=db,
        plan_id=plan_id,
    )

    update_data = data.model_dump(
        exclude_unset=True,
    )

    # --------------------------------------------------------
    # PRICE
    # --------------------------------------------------------

    if (
        "price" in update_data
        and update_data["price"] < MIN_TASK_ACCESS_PRICE
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Task access plan price "
                "cannot be below ₦750."
            ),
        )

    # --------------------------------------------------------
    # NAME
    # --------------------------------------------------------

    if "name" in update_data:
        update_data["name"] = (
            update_data["name"].strip()
        )

        if not update_data["name"]:
            raise HTTPException(
                status_code=400,
                detail="Plan name cannot be empty.",
            )

    # --------------------------------------------------------
    # DESCRIPTION
    # --------------------------------------------------------

    if "description" in update_data:

        if update_data["description"]:
            update_data["description"] = (
                update_data["description"].strip()
            )

    # --------------------------------------------------------
    # APPLY UPDATE
    # --------------------------------------------------------

    for field, value in update_data.items():
        setattr(
            plan,
            field,
            value,
        )

    db.commit()

    db.refresh(plan)

    return plan


# ============================================================
# ACTIVATE / DEACTIVATE
# ============================================================

def set_task_access_plan_status(
    db: Session,
    plan_id: int,
    is_active: bool,
):

    plan = get_task_access_plan(
        db=db,
        plan_id=plan_id,
    )

    plan.is_active = is_active

    db.commit()

    db.refresh(plan)

    return plan
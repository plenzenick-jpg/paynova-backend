from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.user import User


# ============================================================
# GET ALL TRANSACTIONS
# ============================================================

def get_admin_transactions(
    db: Session,
    transaction_type: str | None = None,
    status: str | None = None,
    user_id: int | None = None,
    search: str | None = None,
):
    statement = (
        select(Transaction)
        .order_by(
            Transaction.created_at.desc()
        )
    )

    # --------------------------------------------------------
    # TRANSACTION TYPE
    # --------------------------------------------------------

    if transaction_type:
        statement = statement.where(
            Transaction.transaction_type
            == transaction_type.upper().strip()
        )

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    if status:
        statement = statement.where(
            Transaction.status
            == status.upper().strip()
        )

    # --------------------------------------------------------
    # USER
    # --------------------------------------------------------

    if user_id is not None:
        statement = statement.where(
            Transaction.user_id == user_id
        )

    # --------------------------------------------------------
    # SEARCH
    # --------------------------------------------------------

    if search:
        search_value = (
            f"%{search.strip()}%"
        )

        statement = statement.where(
            or_(
                Transaction.reference.ilike(
                    search_value
                ),
                Transaction.transaction_type.ilike(
                    search_value
                ),
                Transaction.description.ilike(
                    search_value
                ),
            )
        )

    return db.scalars(
        statement
    ).all()


# ============================================================
# GET SINGLE TRANSACTION
# ============================================================

def get_admin_transaction(
    db: Session,
    transaction_id: int,
):
    statement = (
        select(Transaction)
        .where(
            Transaction.id == transaction_id
        )
    )

    return db.scalar(statement)
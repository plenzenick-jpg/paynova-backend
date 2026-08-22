from sqlalchemy.orm import Session

from app.models.deposit_account import DepositAccount
from app.schemas.deposit_account import (
    DepositAccountUpdateRequest,
)


def get_active_deposit_account(
    db: Session,
) -> DepositAccount | None:
    return (
        db.query(DepositAccount)
        .filter(
            DepositAccount.is_active.is_(True)
        )
        .order_by(
            DepositAccount.id.desc()
        )
        .first()
    )


def get_deposit_account(
    db: Session,
) -> DepositAccount | None:
    return (
        db.query(DepositAccount)
        .order_by(
            DepositAccount.id.desc()
        )
        .first()
    )


def update_deposit_account(
    db: Session,
    data: DepositAccountUpdateRequest,
) -> DepositAccount:
    account = get_deposit_account(db)

    if account is None:
        account = DepositAccount(
            bank_name=data.bank_name.strip(),
            account_name=data.account_name.strip(),
            account_number=data.account_number.strip(),
            instructions=(
                data.instructions.strip()
                if data.instructions
                else None
            ),
            is_active=data.is_active,
        )

        db.add(account)

    else:
        account.bank_name = data.bank_name.strip()
        account.account_name = data.account_name.strip()
        account.account_number = data.account_number.strip()
        account.instructions = (
            data.instructions.strip()
            if data.instructions
            else None
        )
        account.is_active = data.is_active

    db.commit()
    db.refresh(account)

    return account
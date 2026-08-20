from app.core.database import engine, Base

# Import every model so SQLAlchemy knows about all tables.
from app.models import (
    User,
    Wallet,
    Transaction,
    Task,
    TaskClaim,
    TaskAccess,
    TaskAccessPlan,
    UserTaskAccess,
)


def main():
    Base.metadata.create_all(
        bind=engine,
        tables=[
            TaskClaim.__table__,
        ],
    )

    print("task_claims table created successfully.")


if __name__ == "__main__":
    main()
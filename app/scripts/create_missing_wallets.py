from app.core.database import SessionLocal
from app.models.user import User
from app.models.wallet import Wallet


def main():
    db = SessionLocal()

    try:
        users = db.query(User).all()

        created = 0

        for user in users:
            existing_wallet = (
                db.query(Wallet)
                .filter(Wallet.user_id == user.id)
                .first()
            )

            if existing_wallet:
                continue

            wallet = Wallet(
                user_id=user.id,
                main_balance=0,
                available_balance=0,
            )

            db.add(wallet)
            created += 1

        db.commit()

        print(
            f"Created {created} missing wallet(s)."
        )

    finally:
        db.close()


if __name__ == "__main__":
    main()
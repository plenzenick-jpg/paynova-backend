from getpass import getpass

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.user import User


Base.metadata.create_all(bind=engine)


def main():
    db = SessionLocal()

    try:
        existing_owner = (
            db.query(User)
            .filter(User.role == "OWNER")
            .first()
        )

        if existing_owner:
            print("An Owner account already exists.")
            return

        print("=== PayNova Owner Setup ===")

        email = input("Owner email: ").strip().lower()
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()

        password = getpass("Owner password: ")
        confirm_password = getpass(
            "Confirm owner password: "
        )

        if password != confirm_password:
            print("Passwords do not match.")
            return

        owner = User(
            email=email,
            password_hash=hash_password(password),
            first_name=first_name,
            last_name=last_name,
            role="OWNER",
            is_active=True,
            is_verified=True,
        )

        db.add(owner)
        db.commit()

        print("Owner account created successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
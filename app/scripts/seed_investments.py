from app.core.database import SessionLocal
from app.services.investment_plan_seed import seed_investment_plans


def main():
    db = SessionLocal()

    try:
        created = seed_investment_plans(db)

        print(
            f"Investment plan seeding complete. "
            f"Created {created} new plan(s)."
        )

    finally:
        db.close()


if __name__ == "__main__":
    main()
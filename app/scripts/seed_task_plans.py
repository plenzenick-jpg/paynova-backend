from decimal import Decimal

from app.core.database import SessionLocal
from app.models.task_access_plan import TaskAccessPlan


PLANS = [
    {
        "name": "Starter",
        "tier": "STARTER",
        "price": Decimal("750"),
        "description": "Entry-level access to available tasks.",
    },
    {
        "name": "Basic",
        "tier": "BASIC",
        "price": Decimal("1500"),
        "description": "Basic task access.",
    },
    {
        "name": "Advanced",
        "tier": "ADVANCED",
        "price": Decimal("2500"),
        "description": "Access to advanced task opportunities.",
    },
    {
        "name": "Pro",
        "tier": "PRO",
        "price": Decimal("5000"),
        "description": "Professional task access.",
    },
    {
        "name": "Premium",
        "tier": "PREMIUM",
        "price": Decimal("7500"),
        "description": "Premium task access.",
    },
    {
        "name": "Exclusive",
        "tier": "EXCLUSIVE",
        "price": Decimal("10000"),
        "description": "Exclusive task access.",
    },
]


def main():
    db = SessionLocal()

    try:
        created = 0

        for plan_data in PLANS:
            existing = (
                db.query(TaskAccessPlan)
                .filter(
                    TaskAccessPlan.tier
                    == plan_data["tier"]
                )
                .first()
            )

            if existing:
                continue

            plan = TaskAccessPlan(
                name=plan_data["name"],
                tier=plan_data["tier"],
                price=plan_data["price"],
                description=plan_data["description"],
                is_active=True,
            )

            db.add(plan)
            created += 1

        db.commit()

        print(
            f"Created {created} task access plan(s)."
        )

    finally:
        db.close()


if __name__ == "__main__":
    main()
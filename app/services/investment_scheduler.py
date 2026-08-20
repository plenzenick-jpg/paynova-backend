from apscheduler.schedulers.background import BackgroundScheduler

from app.core.database import SessionLocal
from app.services.investment_cycle_service import (
    process_due_investments,
)


scheduler = BackgroundScheduler()


def run_investment_cycle():
    """
    Check and process all investment payouts that are due.
    """

    db = SessionLocal()

    try:
        processed = process_due_investments(db)

        if processed:
            print(
                f"[INVESTMENT] Processed {processed} investment(s)."
            )

    except Exception as error:
        db.rollback()

        print(
            f"[INVESTMENT ERROR] {error}"
        )

    finally:
        db.close()


def start_investment_scheduler():
    """
    Start the automatic investment payout scheduler.
    """

    if scheduler.running:
        return

    scheduler.add_job(
        run_investment_cycle,
        trigger="interval",
        minutes=1,
        id="investment_cycle",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    scheduler.start()

    print(
        "[INVESTMENT] Automatic investment scheduler started."
    )


def stop_investment_scheduler():
    """
    Stop the investment scheduler.
    """

    if scheduler.running:
        scheduler.shutdown(
            wait=False
        )

        print(
            "[INVESTMENT] Scheduler stopped."
        )
import logging
from threading import Event, Thread

from app.core.database import SessionLocal
from app.services.task_expiration_service import (
    expire_task_claims,
)


logger = logging.getLogger(__name__)


# ============================================================
# SCHEDULER STATE
# ============================================================

_stop_event = Event()
_scheduler_thread: Thread | None = None


# ============================================================
# TASK EXPIRATION LOOP
# ============================================================

def run_task_expiration():
    """
    Background loop that checks for expired
    task claims every minute.
    """

    while not _stop_event.is_set():

        db = SessionLocal()

        try:
            expired_count = expire_task_claims(
                db=db,
            )

            if expired_count:
                logger.info(
                    "Expired %s task claims.",
                    expired_count,
                )

        except Exception:
            logger.exception(
                "Task expiration job failed."
            )

        finally:
            db.close()

        # ----------------------------------------------------
        # Wait one minute.
        #
        # Event.wait() allows the loop to stop immediately
        # when stop_task_scheduler() is called.
        # ----------------------------------------------------

        _stop_event.wait(60)


# ============================================================
# START
# ============================================================

def start_task_scheduler():
    global _scheduler_thread

    if (
        _scheduler_thread is not None
        and _scheduler_thread.is_alive()
    ):
        logger.info(
            "Task expiration scheduler is already running."
        )
        return

    _stop_event.clear()

    _scheduler_thread = Thread(
        target=run_task_expiration,
        name="paynova-task-expiration",
        daemon=True,
    )

    _scheduler_thread.start()

    logger.info(
        "PayNova task expiration scheduler started."
    )


# ============================================================
# STOP
# ============================================================

def stop_task_scheduler():
    global _scheduler_thread

    if _scheduler_thread is None:
        return

    _stop_event.set()

    _scheduler_thread.join(
        timeout=5
    )

    _scheduler_thread = None

    logger.info(
        "PayNova task expiration scheduler stopped."
    )
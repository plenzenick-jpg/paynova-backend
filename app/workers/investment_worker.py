import asyncio
import logging

from app.core.database import SessionLocal
from app.services.investment_payout_service import (
    process_investment_payouts,
)


logger = logging.getLogger(__name__)


async def investment_worker():
    """
    Continuously checks for investment payouts that are due.

    The worker checks once every 60 seconds.
    """

    logger.info("Investment payout worker started.")

    while True:
        db = SessionLocal()

        try:
            processed = process_investment_payouts(db)

            if processed:
                logger.info(
                    "Processed %s investment payout(s).",
                    processed,
                )

        except Exception:
            db.rollback()

            logger.exception(
                "Error while processing investment payouts."
            )

        finally:
            db.close()

        await asyncio.sleep(60)
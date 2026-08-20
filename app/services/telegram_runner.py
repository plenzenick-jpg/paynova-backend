import asyncio

from app.services.telegram_bot import (
    start_handler,
    task_verification_callback
)

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
)

from app.core.config import settings


def create_telegram_application():
    application = (
        Application.builder()
        .token(settings.telegram_bot_token)
        .build()
    )

    # /start
    application.add_handler(
        CommandHandler(
            "start",
            start_handler,
        )
    )

    # Task verification buttons
    application.add_handler(
        CallbackQueryHandler(
            task_verification_callback,
            pattern=r"^(verify_task|cancel_task):",
        )
    )

    return application

async def run_telegram_bot():
    application = create_telegram_application()

    await application.initialize()
    await application.start()
    await application.updater.start_polling()

    print("Telegram bot is running...")

    try:
        while True:
            await asyncio.sleep(3600)

    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()


if __name__ == "__main__":
    asyncio.run(run_telegram_bot())
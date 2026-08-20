from decimal import Decimal

from telegram import Bot

from app.core.config import settings


async def send_telegram_notification(
    telegram_user_id: int,
    message: str,
):
    bot = Bot(
        token=settings.telegram_bot_token
    )

    try:
        await bot.send_message(
            chat_id=telegram_user_id,
            text=message,
            parse_mode="Markdown",
        )

    finally:
        await bot.shutdown()


async def notify_task_reward(
    telegram_user_id: int,
    task_title: str,
    reward: Decimal,
    task_balance: Decimal | None = None,
):
    message = (
        "🎉 *Task Reward Credited!*\n\n"
        f"📋 *Task:* {task_title}\n"
        f"💰 *Reward:* ₦{reward:,.2f}\n\n"
    )

    if task_balance is not None:
        message += (
            f"💳 *Task Balance:* "
            f"₦{task_balance:,.2f}\n\n"
        )

    message += (
        "Your reward has been successfully "
        "added to your PayNova Task Balance. 🚀"
    )

    await send_telegram_notification(
        telegram_user_id=telegram_user_id,
        message=message,
    )
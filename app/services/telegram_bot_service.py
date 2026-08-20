from telegram import Bot
from telegram.error import TelegramError

from app.core.config import settings


VALID_MEMBER_STATUSES = {
    "creator",
    "administrator",
    "member",
}


async def get_telegram_member_status(
    telegram_user_id: int,
    chat_id: str,
) -> str:

    bot = Bot(token=settings.telegram_bot_token)

    try:
        member = await bot.get_chat_member(
            chat_id=chat_id,
            user_id=telegram_user_id,
        )

        return member.status

    except TelegramError:
        return "NOT_FOUND"

    finally:
        await bot.shutdown()


async def verify_telegram_membership(
    telegram_user_id: int,
    chat_id: str,
) -> bool:

    status = await get_telegram_member_status(
        telegram_user_id=telegram_user_id,
        chat_id=chat_id,
    )

    return status in VALID_MEMBER_STATUSES
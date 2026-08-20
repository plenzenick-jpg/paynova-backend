from telegram import Bot
from telegram.error import TelegramError

from app.core.config import settings


async def verify_telegram_membership(
    telegram_user_id: int,
    chat_id: int | str,
) -> bool:
    bot = Bot(token=settings.telegram_bot_token)

    try:
        member = await bot.get_chat_member(
            chat_id=chat_id,
            user_id=telegram_user_id,
        )

        return member.status in {
            "member",
            "administrator",
            "creator",
        }

    except TelegramError:
        return False
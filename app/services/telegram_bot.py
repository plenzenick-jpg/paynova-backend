from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from app.core.database import SessionLocal

from app.services.telegram_connection_service import (
    connect_user_from_telegram,
)

from app.services.telegram_bot_service import (
    verify_telegram_membership,
)
from app.core.config import settings

from app.services.telegram_task_verification_service import (
    get_telegram_task_verification,
    verify_telegram_task,
)


# ============================================================
# START HANDLER
# ============================================================

async def start_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    if not update.effective_user or not update.message:
        return

    telegram_user = update.effective_user

    # ========================================================
    # NO TOKEN
    # ========================================================

    if not context.args:
        await update.message.reply_text(
            "👋 Welcome to PayNova!\n\n"
            "You can connect your Telegram account "
            "or verify tasks using links from the "
            "PayNova app."
        )
        return

    token = context.args[0]

    # ========================================================
    # TELEGRAM CONNECTION TOKEN
    # ========================================================

    if token.startswith("connect_"):
        await handle_connection_token(
            update=update,
            context=context,
            token=token,
        )
        return

    # ========================================================
    # TASK VERIFICATION TOKEN
    # ========================================================

    if token.startswith("task_"):
        await handle_task_verification(
            update=update,
            context=context,
            token=token,
        )
        return

    # ========================================================
    # INVALID TOKEN
    # ========================================================

    await update.message.reply_text(
        "❌ Invalid PayNova link.\n\n"
        "Please generate a new link from the "
        "PayNova app."
    )


# ============================================================
# CONNECTION TOKEN
# ============================================================

async def handle_connection_token(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    token: str,
):
    if not update.effective_user or not update.message:
        return

    telegram_user = update.effective_user

    db = SessionLocal()

    try:
        # ----------------------------------------------------
        # CHECK PAYNOVA COMMUNITY MEMBERSHIP
        # ----------------------------------------------------

        is_member = await verify_telegram_membership(
            telegram_user_id=telegram_user.id,
            chat_id=settings.telegram_community_id,
        )

        if not is_member:
            await update.message.reply_text(
                "❌ Telegram connection failed.\n\n"
                "You must join the PayNova Telegram "
                "community before connecting your account.\n\n"
                "After joining the community, open your "
                "PayNova connection link again."
            )
            return

        # ----------------------------------------------------
        # CONNECT ACCOUNT
        # ----------------------------------------------------

        user = connect_user_from_telegram(
            db=db,
            token=token,
            telegram_user_id=telegram_user.id,
            telegram_username=telegram_user.username,
        )

        await update.message.reply_text(
            "✅ *Telegram connected successfully!*\n\n"
            f"PayNova account: `{user.email}`\n\n"
            "You can now return to PayNova and "
            "verify Telegram tasks. 🚀",
            parse_mode="Markdown",
        )

    except Exception:
        await update.message.reply_text(
            "❌ Telegram connection failed.\n\n"
            "The connection link may be invalid, "
            "expired, or already used.\n\n"
            "Please generate a new connection link "
            "from PayNova."
        )

    finally:
        db.close()


# ============================================================
# TASK VERIFICATION
# ============================================================

async def handle_task_verification(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    token: str,
):
    if not update.effective_user or not update.message:
        return

    telegram_user = update.effective_user

    db = SessionLocal()

    try:
        # ----------------------------------------------------
        # REMOVE TASK_ PREFIX
        # ----------------------------------------------------

        verification_token = token

        # ----------------------------------------------------
        # GET VERIFICATION DATA
        # ----------------------------------------------------

        verification = get_telegram_task_verification(
            db=db,
            token=verification_token,
        )

        if not verification:
            await update.message.reply_text(
                "❌ This task verification link is "
                "invalid, expired, or already used.\n\n"
                "Please return to PayNova and generate "
                "a new verification link."
            )
            return

        task = verification["task"]
        claim = verification["claim"]
        user = verification["user"]

        # ----------------------------------------------------
        # TELEGRAM ACCOUNT SECURITY CHECK
        # ----------------------------------------------------

        if not user.telegram_connected:
            await update.message.reply_text(
                "❌ Your Telegram account is not connected "
                "to PayNova.\n\n"
                "Please connect Telegram from the PayNova "
                "app first."
            )
            return

        if user.telegram_user_id != telegram_user.id:
            await update.message.reply_text(
                "❌ This verification link belongs to "
                "another Telegram account."
            )
            return

        # ----------------------------------------------------
        # CHECK CLAIM
        # ----------------------------------------------------

        if claim.reward_paid:
            await update.message.reply_text(
                "⚠️ This task has already been completed."
            )
            return

        if claim.status != "CLAIMED":
            await update.message.reply_text(
                "❌ This task cannot be verified because "
                f"its current status is {claim.status}."
            )
            return

        # ----------------------------------------------------
        # TASK PREVIEW
        # ----------------------------------------------------

        reward = claim.reward

        task_message = (
            "📋 *PayNova Task Verification*\n\n"
            f"🎯 *Task:* {task.title}\n\n"
            f"📝 {task.description}\n\n"
            f"💰 *Reward:* ₦{reward:,.2f}\n\n"
            "PayNova will check whether your Telegram "
            "account is a member of the required "
            "Telegram channel or group.\n\n"
            "Are you ready to verify this task?"
        )

        keyboard = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "✅ Verify Task",
                        callback_data=(
                            f"verify_task:{verification_token}"
                        ),
                    ),
                ],
                [
                    InlineKeyboardButton(
                        "❌ Cancel",
                        callback_data=(
                            f"cancel_task:{verification_token}"
                        ),
                    ),
                ],
            ]
        )

        await update.message.reply_text(
            task_message,
            parse_mode="Markdown",
            reply_markup=keyboard,
        )

    except Exception:
        await update.message.reply_text(
            "❌ Unable to load this task verification.\n\n"
            "The link may be invalid, expired, or already "
            "used. Please generate a new link from PayNova."
        )

    finally:
        db.close()


# ============================================================
# TASK VERIFICATION CALLBACK
# ============================================================

async def task_verification_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    query = update.callback_query

    if not query:
        return

    await query.answer()

    if not query.data:
        return

    # ========================================================
    # CANCEL
    # ========================================================

    if query.data.startswith("cancel_task:"):

        await query.edit_message_text(
            "❌ Task verification cancelled.\n\n"
            "You can return to PayNova and try again "
            "whenever you're ready."
        )

        return

    # ========================================================
    # VERIFY
    # ========================================================

    if not query.data.startswith("verify_task:"):
        return

    token = query.data.split(":", 1)[1]

    telegram_user = query.from_user

    db = SessionLocal()

    try:

        # ----------------------------------------------------
        # GET TOKEN
        # ----------------------------------------------------

        from app.services.task_verification_token_service import (
            get_verification_token,
        )

        verification_token = get_verification_token(
            db=db,
            token=token,
        )

        if not verification_token:
            await query.edit_message_text(
                "❌ This verification link is invalid, "
                "expired, or already used.\n\n"
                "Please return to PayNova and generate "
                "a new verification link."
            )
            return

        # ----------------------------------------------------
        # GET USER
        # ----------------------------------------------------

        from app.models.user import User

        user = db.get(
            User,
            verification_token.user_id,
        )

        if not user:
            await query.edit_message_text(
                "❌ PayNova account not found."
            )
            return

        # ----------------------------------------------------
        # TELEGRAM SECURITY CHECK
        # ----------------------------------------------------

        if user.telegram_user_id != telegram_user.id:
            await query.edit_message_text(
                "❌ This verification link belongs to "
                "another Telegram account.\n\n"
                "Please open the verification link from "
                "the Telegram account connected to PayNova."
            )
            return

        # ----------------------------------------------------
        # VERIFY TASK
        # ----------------------------------------------------

        result = await verify_telegram_task(
            db=db,
            token=token,
        )

        reward = result["reward"]
        task_title = result["task_title"]

        # ----------------------------------------------------
        # SUCCESS
        # ----------------------------------------------------

        await query.edit_message_text(
            "🎉 *Task Completed Successfully!*\n\n"
            f"📋 *Task:* {task_title}\n"
            f"💰 *Reward:* ₦{reward:,.2f}\n\n"
            "The reward has been added to your "
            "*PayNova Task Balance*. 💰\n\n"
            "You can return to the PayNova app to "
            "view your updated balance.",
            parse_mode="Markdown",
        )

    except Exception as error:

        if hasattr(error, "detail"):

            detail = error.detail

            if isinstance(detail, dict):
                message = detail.get(
                    "message",
                    "Task verification failed.",
                )
            else:
                message = str(detail)

        else:
            message = (
                "Unable to verify this task right now. "
                "Please try again."
            )

        await query.edit_message_text(
            "❌ *Verification Failed*\n\n"
            f"{message}",
            parse_mode="Markdown",
        )

    finally:
        db.close()
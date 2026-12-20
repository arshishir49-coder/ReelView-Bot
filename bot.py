"""ReelView Bot — entry point.

Run with:   python bot.py
"""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from telegram import BotCommand, Update
from telegram.error import TelegramError
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import config
from database import Database
from handlers import admin, dashboard, reels, start
from texts import t

log = logging.getLogger("reelview")


def setup_logging() -> None:
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s")
    root = logging.getLogger()
    root.setLevel(getattr(logging, config.LOG_LEVEL, logging.INFO))

    console = logging.StreamHandler()
    console.setFormatter(fmt)
    root.addHandler(console)

    file_handler = RotatingFileHandler(
        config.LOG_DIR / "bot.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)
    root.addHandler(file_handler)

    # Keep third-party libraries quiet (httpx logs full URLs including the bot token!)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


async def post_init(app: Application) -> None:
    db = Database(config.DB_PATH)
    await db.init()
    app.bot_data["db"] = db

    commands = {
        "en": [
            BotCommand("start", "Open the main menu"),
            BotCommand("menu", "Main menu"),
            BotCommand("help", "How the bot works"),
            BotCommand("cancel", "Cancel current action"),
        ],
        "bn": [
            BotCommand("start", "মূল মেনু খুলুন"),
            BotCommand("menu", "মূল মেনু"),
            BotCommand("help", "বট কীভাবে কাজ করে"),
            BotCommand("cancel", "চলমান কাজ বাতিল"),
        ],
    }
    try:
        await app.bot.set_my_commands(commands["en"])
        await app.bot.set_my_commands(commands["bn"], language_code="bn")
    except TelegramError as exc:
        log.warning("Could not set bot commands: %s", exc)

    me = await app.bot.get_me()
    log.info("Bot started as @%s (admins: %s)", me.username, sorted(config.ADMIN_IDS) or "none")


async def post_shutdown(app: Application) -> None:
    db: Database = app.bot_data.get("db")
    if db:
        await db.close()
    log.info("Bot stopped.")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.error("Unhandled exception while processing an update", exc_info=context.error)
    if isinstance(update, Update) and update.effective_chat:
        lang = config.DEFAULT_LANGUAGE
        if context.user_data:
            lang = context.user_data.get("lang", lang)
        try:
            await context.bot.send_message(update.effective_chat.id, t(lang, "error_generic"))
        except TelegramError:
            pass


def build_application() -> Application:
    app = (
        ApplicationBuilder()
        .token(config.BOT_TOKEN)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .concurrent_updates(True)
        .build()
    )

    private = filters.ChatType.PRIVATE

    # --- commands
    app.add_handler(CommandHandler("start", start.start_command, filters=private))
    app.add_handler(CommandHandler("menu", start.menu_command, filters=private))
    app.add_handler(CommandHandler("help", start.help_command, filters=private))
    app.add_handler(CommandHandler("cancel", start.cancel_command, filters=private))
    app.add_handler(CommandHandler("admin", admin.admin_command, filters=private))

    # --- inline buttons
    app.add_handler(CallbackQueryHandler(start.menu_callback, pattern=r"^menu:(main|help|lang)$"))
    app.add_handler(CallbackQueryHandler(start.language_callback, pattern=r"^lang:(bn|en)$"))
    app.add_handler(CallbackQueryHandler(reels.add_prompt, pattern=r"^menu:add$"))
    app.add_handler(CallbackQueryHandler(reels.my_reels, pattern=r"^(menu:myreels|reels:page:\d+)$"))
    app.add_handler(CallbackQueryHandler(reels.target_callback, pattern=r"^target:\d+:(\d+|custom)$"))
    app.add_handler(
        CallbackQueryHandler(reels.reel_callback, pattern=r"^reel:(view|refresh|views|target|del|delok):\d+$")
    )
    app.add_handler(CallbackQueryHandler(dashboard.user_dashboard, pattern=r"^menu:dashboard$"))
    app.add_handler(CallbackQueryHandler(dashboard.history, pattern=r"^dash:history$"))
    app.add_handler(CallbackQueryHandler(admin.admin_callback, pattern=r"^(menu:admin|adm:.+)$"))

    # --- free text (must be last)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & private, start.route_text))

    app.add_error_handler(error_handler)
    return app


def main() -> None:
    setup_logging()
    config.validate()
    app = build_application()
    log.info("Starting ReelView Bot (long polling)…")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()

"""Shared handler helpers: access guard, safe replying, small accessors."""
from __future__ import annotations

import functools
import logging
from typing import Awaitable, Callable, Optional

from telegram import InlineKeyboardMarkup, LinkPreviewOptions, Message, Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError
from telegram.ext import ContextTypes

import config
from database import Database
from texts import t

log = logging.getLogger(__name__)

NO_PREVIEW = LinkPreviewOptions(is_disabled=True)

Handler = Callable[[Update, ContextTypes.DEFAULT_TYPE], Awaitable[None]]


def is_admin(user_id: int) -> bool:
    return user_id in config.ADMIN_IDS


def get_lang(context: ContextTypes.DEFAULT_TYPE) -> str:
    return context.user_data.get("lang", config.DEFAULT_LANGUAGE)


def get_db(context: ContextTypes.DEFAULT_TYPE) -> Database:
    return context.application.bot_data["db"]


async def respond(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    text: str,
    markup: Optional[InlineKeyboardMarkup] = None,
    *,
    new_message: bool = False,
) -> Optional[Message]:
    """Edit the current message for button taps, otherwise send a new one."""
    query = update.callback_query
    if query is not None:
        try:
            await query.answer()
        except TelegramError:
            pass  # already answered / too old — harmless
        if not new_message:
            try:
                edited = await query.edit_message_text(
                    text,
                    parse_mode=ParseMode.HTML,
                    reply_markup=markup,
                    link_preview_options=NO_PREVIEW,
                )
                return edited if isinstance(edited, Message) else None
            except BadRequest as exc:
                if "not modified" in str(exc).lower():
                    return None
                log.debug("edit failed (%s) — sending a new message instead", exc)

    chat = update.effective_chat
    if chat is None:
        return None
    return await context.bot.send_message(
        chat.id,
        text,
        parse_mode=ParseMode.HTML,
        reply_markup=markup,
        link_preview_options=NO_PREVIEW,
    )


def guard(admin_only: bool = False) -> Callable[[Handler], Handler]:
    """Decorator: registers the user, loads language, blocks banned users,
    enforces maintenance mode and (optionally) admin-only access."""

    def decorator(func: Handler) -> Handler:
        @functools.wraps(func)
        async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
            user = update.effective_user
            if user is None or user.is_bot:
                return
            db = get_db(context)
            is_new = await db.upsert_user(user.id, user.username, user.first_name)
            row = await db.get_user(user.id)
            lang = (row or {}).get("language", config.DEFAULT_LANGUAGE)
            context.user_data["lang"] = lang
            context.user_data["is_new"] = is_new
            admin = is_admin(user.id)

            if row and row["is_banned"] and not admin:
                await respond(update, context, t(lang, "banned"))
                return
            if not admin and await db.get_setting("maintenance", "0") == "1":
                await respond(update, context, t(lang, "maintenance"))
                return
            if admin_only and not admin:
                context.user_data.pop("state", None)
                await respond(update, context, t(lang, "not_admin"))
                return
            await func(update, context)

        return wrapper

    return decorator

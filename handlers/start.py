"""Entry points: /start, main menu, language, help and the text-message router."""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from handlers import admin, reels
from handlers.common import get_db, get_lang, guard, is_admin, respond
from keyboards.menus import home_kb, language_kb, main_menu
from services.instagram import parse_reel_url
from texts import t
from utils import esc


async def _show_main(update: Update, context: ContextTypes.DEFAULT_TYPE, prefix: str = "") -> None:
    lang = get_lang(context)
    user = update.effective_user
    text = t(lang, "welcome", name=esc(user.first_name or "friend"))
    if prefix:
        text = prefix + "\n\n" + text
    await respond(update, context, text, main_menu(lang, is_admin(user.id)))


@guard()
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("state", None)
    if context.user_data.get("is_new"):
        # First visit: let the user pick a language before anything else.
        await respond(update, context, t("bn", "choose_language"), language_kb())
        return
    await _show_main(update, context)


@guard()
async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("state", None)
    await _show_main(update, context)


@guard()
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    await respond(update, context, t(lang, "help"), home_kb(lang))


@guard()
async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    context.user_data.pop("state", None)
    await respond(update, context, t(lang, "cancelled"), main_menu(lang, is_admin(update.effective_user.id)))


@guard()
async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """menu:main | menu:help | menu:lang"""
    lang = get_lang(context)
    action = update.callback_query.data.split(":")[1]
    context.user_data.pop("state", None)
    if action == "main":
        await _show_main(update, context)
    elif action == "help":
        await respond(update, context, t(lang, "help"), home_kb(lang))
    elif action == "lang":
        await respond(update, context, t(lang, "choose_language"), language_kb())


@guard()
async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    new_lang = update.callback_query.data.split(":")[1]
    if new_lang not in ("bn", "en"):
        return
    user = update.effective_user
    db = get_db(context)
    await db.set_language(user.id, new_lang)
    await db.log_activity(user.id, "lang_changed", new_lang)
    context.user_data["lang"] = new_lang
    await _show_main(update, context, t(new_lang, "lang_set"))


@guard()
async def route_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Dispatch plain text messages according to the user's current state."""
    state = context.user_data.get("state")

    if state == "await_url":
        await reels.handle_url_input(update, context)
    elif state == "await_custom_target":
        await reels.handle_custom_target(update, context)
    elif state == "await_views":
        await reels.handle_views_input(update, context)
    elif state in ("await_user_id", "await_maxreels", "await_broadcast"):
        await admin.handle_admin_text(update, context, state)
    elif parse_reel_url(update.effective_message.text or ""):
        # Convenience: a pasted Reel link works even without pressing "Add Reel".
        await reels.handle_url_input(update, context)
    else:
        lang = get_lang(context)
        await update.effective_message.reply_html(
            t(lang, "hint_unknown"), reply_markup=main_menu(lang, is_admin(update.effective_user.id))
        )

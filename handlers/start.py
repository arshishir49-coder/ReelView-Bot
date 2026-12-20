"""Entry points: /start, main menu, language, help and the text-message router."""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from handlers import admin, dashboard, reels
from handlers.common import get_db, get_lang, guard, is_admin, respond
from keyboards.menus import home_kb, language_kb, main_menu
from services.instagram import parse_reel_url
from texts import TEXTS, t
from utils import esc

# Text of every main-menu button (both languages) -> its key
_BUTTON_KEYS = ("btn_add", "btn_my_reels", "btn_dashboard", "btn_language", "btn_help", "btn_admin")
MENU_BUTTONS: dict[str, str] = {TEXTS[lang][key]: key for lang in TEXTS for key in _BUTTON_KEYS}


async def _show_main(
    update: Update, context: ContextTypes.DEFAULT_TYPE, prefix: str = "", full: bool = True
) -> None:
    """Send the main menu. It is always a NEW message because the menu is a
    reply keyboard (it cannot be attached by editing an old message)."""
    lang = get_lang(context)
    user = update.effective_user
    if full:
        text = t(lang, "welcome", name=esc(user.first_name or "friend"))
    else:
        text = t(lang, "main_menu")
    if prefix:
        text = prefix + "\n\n" + text
    await respond(update, context, text, main_menu(lang, is_admin(user.id)), new_message=True)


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
    await _show_main(update, context, full=False)


@guard()
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    await respond(update, context, t(lang, "help"), home_kb(lang))


@guard()
async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("state", None)
    await _show_main(update, context, t(get_lang(context), "cancelled"), full=False)


@guard()
async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Inline buttons: menu:main | menu:help | menu:lang"""
    lang = get_lang(context)
    action = update.callback_query.data.split(":")[1]
    context.user_data.pop("state", None)
    if action == "main":
        await _show_main(update, context, full=False)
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
    # Re-send the keyboard so the buttons switch to the new language.
    await _show_main(update, context, t(new_lang, "lang_set"))


async def _press_menu_button(update: Update, context: ContextTypes.DEFAULT_TYPE, key: str) -> None:
    """A main-menu keyboard button was tapped (it arrives as a plain text message)."""
    lang = get_lang(context)
    if key == "btn_add":
        await reels.add_prompt.__wrapped__(update, context)
    elif key == "btn_my_reels":
        await reels.my_reels.__wrapped__(update, context)
    elif key == "btn_dashboard":
        await dashboard.user_dashboard.__wrapped__(update, context)
    elif key == "btn_language":
        await respond(update, context, t(lang, "choose_language"), language_kb())
    elif key == "btn_help":
        await respond(update, context, t(lang, "help"), home_kb(lang))
    elif key == "btn_admin":
        if is_admin(update.effective_user.id):
            await admin.admin_command.__wrapped__(update, context)
        else:
            await respond(update, context, t(lang, "not_admin"))


@guard()
async def route_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Dispatch plain text: menu buttons first, then the user's current state."""
    text = (update.effective_message.text or "").strip()

    button = MENU_BUTTONS.get(text)
    if button:
        context.user_data.pop("state", None)
        await _press_menu_button(update, context, button)
        return

    state = context.user_data.get("state")
    if state == "await_url":
        await reels.handle_url_input(update, context)
    elif state == "await_custom_target":
        await reels.handle_custom_target(update, context)
    elif state == "await_views":
        await reels.handle_views_input(update, context)
    elif state in ("await_user_id", "await_maxreels", "await_broadcast"):
        await admin.handle_admin_text(update, context, state)
    elif parse_reel_url(text):
        # Convenience: a pasted Reel link works even without pressing "Add Reel".
        await reels.handle_url_input(update, context)
    else:
        lang = get_lang(context)
        await update.effective_message.reply_html(
            t(lang, "hint_unknown"), reply_markup=main_menu(lang, is_admin(update.effective_user.id))
        )

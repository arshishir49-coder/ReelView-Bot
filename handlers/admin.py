"""Admin dashboard: statistics, user management, settings and broadcasts."""
from __future__ import annotations

import asyncio
import logging

from telegram import Update
from telegram.constants import ParseMode
from telegram.error import Forbidden, RetryAfter, TelegramError
from telegram.ext import ContextTypes

from handlers.common import get_db, get_lang, guard, is_admin, respond
from keyboards.menus import (
    USERS_PAGE_SIZE,
    admin_back_kb,
    admin_menu_kb,
    admin_settings_kb,
    admin_user_kb,
    admin_users_kb,
    broadcast_confirm_kb,
    total_pages,
)
from texts import t
from utils import esc, fmt_num, short_time

log = logging.getLogger(__name__)

BROADCAST_MAX_LEN = 3500


# ------------------------------------------------------------------ screens
async def _panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    await respond(update, context, t(lang, "admin_panel"), admin_menu_kb(lang))


async def _stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    s = await get_db(context).global_stats()
    text = t(
        lang,
        "admin_stats",
        total_users=fmt_num(s["total_users"]),
        active_users=fmt_num(s["active_users"]),
        new_today=fmt_num(s["new_today"]),
        banned_users=fmt_num(s["banned_users"]),
        total_reels=fmt_num(s["total_reels"]),
        completed_reels=fmt_num(s["completed_reels"]),
        pending_reels=fmt_num(s["total_reels"] - s["completed_reels"]),
        activity_today=fmt_num(s["activity_today"]),
    )
    await respond(update, context, text, admin_back_kb(lang))


async def _users(update: Update, context: ContextTypes.DEFAULT_TYPE, page: int) -> None:
    lang = get_lang(context)
    db = get_db(context)
    count = await db.count_users()
    pages = total_pages(count, USERS_PAGE_SIZE)
    page = max(0, min(page, pages - 1))
    users = await db.list_users(page * USERS_PAGE_SIZE, USERS_PAGE_SIZE)
    await respond(
        update,
        context,
        t(lang, "admin_users_title", page=page + 1, pages=pages),
        admin_users_kb(lang, users, page, pages),
    )


async def _user_detail(
    update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int, prefix: str = ""
) -> None:
    lang = get_lang(context)
    db = get_db(context)
    row = await db.get_user(user_id)
    if not row:
        await respond(update, context, t(lang, "user_not_found"), admin_back_kb(lang))
        return
    stats = await db.user_stats(user_id)
    banned = bool(row["is_banned"])
    text = t(
        lang,
        "admin_user",
        name=esc(row["first_name"] or "—"),
        uid=row["user_id"],
        username=("@" + esc(row["username"])) if row["username"] else "—",
        lang=row["language"],
        joined=short_time(row["joined_at"]),
        last=short_time(row["last_active"]),
        reels=stats["total"],
        completed=stats["completed"],
        status=t(lang, "user_banned" if banned else "user_active"),
    )
    if prefix:
        text = prefix + "\n\n" + text
    await respond(update, context, text, admin_user_kb(lang, user_id, banned))


async def _settings(update: Update, context: ContextTypes.DEFAULT_TYPE, prefix: str = "") -> None:
    lang = get_lang(context)
    db = get_db(context)
    maintenance = await db.get_setting("maintenance", "0") == "1"
    text = t(
        lang,
        "admin_settings",
        maintenance=t(lang, "on" if maintenance else "off"),
        max_reels=await db.get_setting("max_reels", "20"),
    )
    if prefix:
        text = prefix + "\n\n" + text
    await respond(update, context, text, admin_settings_kb(lang))


# ---------------------------------------------------------------- broadcast
async def _run_broadcast(context: ContextTypes.DEFAULT_TYPE, admin_id: int, lang: str, text: str) -> None:
    db = get_db(context)
    ok = fail = 0
    for uid in await db.all_user_ids():
        for attempt in (1, 2):
            try:
                await context.bot.send_message(uid, text)
                ok += 1
                break
            except RetryAfter as exc:
                await asyncio.sleep(exc.retry_after + 1)
                if attempt == 2:
                    fail += 1
            except Forbidden:
                fail += 1  # user blocked the bot
                break
            except TelegramError as exc:
                log.warning("Broadcast to %s failed: %s", uid, exc)
                fail += 1
                break
        await asyncio.sleep(0.05)  # stay well below Telegram's rate limit
    try:
        await context.bot.send_message(
            admin_id, t(lang, "broadcast_done", ok=ok, fail=fail), parse_mode=ParseMode.HTML
        )
    except TelegramError:
        pass
    log.info("Broadcast finished: ok=%s fail=%s", ok, fail)


# ------------------------------------------------------------ entry points
@guard(admin_only=True)
async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("state", None)
    await _panel(update, context)


@guard(admin_only=True)
async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles menu:admin and every adm:* button."""
    lang = get_lang(context)
    db = get_db(context)
    data = update.callback_query.data
    parts = data.split(":")
    action = "home" if data == "menu:admin" else parts[1]
    arg = parts[2] if len(parts) > 2 else ""
    context.user_data.pop("state", None)

    if action == "home":
        await _panel(update, context)
    elif action == "stats":
        await _stats(update, context)
    elif action == "users":
        await _users(update, context, int(arg or 0))
    elif action == "user":
        await _user_detail(update, context, int(arg))
    elif action in ("ban", "unban"):
        uid = int(arg)
        if action == "ban" and is_admin(uid):
            await _user_detail(update, context, uid, t(lang, "cannot_ban_admin"))
            return
        await db.set_banned(uid, action == "ban")
        log.info("Admin %s %sned user %s", update.effective_user.id, action, uid)
        await _user_detail(update, context, uid, t(lang, f"{action}_done", uid=uid))
    elif action == "find":
        context.user_data["state"] = "await_user_id"
        await respond(update, context, t(lang, "ask_user_id"), admin_back_kb(lang))
    elif action == "settings":
        await _settings(update, context)
    elif action == "maint":
        current = await db.get_setting("maintenance", "0")
        await db.set_setting("maintenance", "0" if current == "1" else "1")
        await _settings(update, context, t(lang, "setting_saved"))
    elif action == "maxreels":
        context.user_data["state"] = "await_maxreels"
        await respond(update, context, t(lang, "ask_max_reels"), admin_back_kb(lang))
    elif action == "bc":
        context.user_data["state"] = "await_broadcast"
        await respond(update, context, t(lang, "ask_broadcast"), admin_back_kb(lang))
    elif action == "bcno":
        context.user_data.pop("broadcast_text", None)
        await _panel(update, context)
    elif action == "bcgo":
        text = context.user_data.pop("broadcast_text", None)
        if not text:
            await _panel(update, context)
            return
        await respond(update, context, t(lang, "broadcast_started"), admin_back_kb(lang))
        context.application.create_task(
            _run_broadcast(context, update.effective_user.id, lang, text), update=update
        )


async def handle_admin_text(update: Update, context: ContextTypes.DEFAULT_TYPE, state: str) -> None:
    """Text input for admin states (called by the text router)."""
    lang = get_lang(context)
    db = get_db(context)
    message = update.effective_message
    text = (message.text or "").strip()

    if not is_admin(update.effective_user.id):
        context.user_data.pop("state", None)
        return

    if state == "await_user_id":
        context.user_data.pop("state", None)
        if text.isdigit():
            await _user_detail(update, context, int(text))
        else:
            await message.reply_html(t(lang, "user_not_found"), reply_markup=admin_back_kb(lang))

    elif state == "await_maxreels":
        if text.isdigit() and 1 <= int(text) <= 500:
            context.user_data.pop("state", None)
            await db.set_setting("max_reels", str(int(text)))
            await _settings(update, context, t(lang, "setting_saved"))
        else:
            await message.reply_html(t(lang, "ask_max_reels"), reply_markup=admin_back_kb(lang))

    elif state == "await_broadcast":
        if not text:
            return
        context.user_data.pop("state", None)
        text = text[:BROADCAST_MAX_LEN]
        context.user_data["broadcast_text"] = text
        count = len(await db.all_user_ids())
        await message.reply_html(
            t(lang, "broadcast_preview", text=esc(text), count=count),
            reply_markup=broadcast_confirm_kb(lang),
        )

"""Reel submission, target selection, progress view and management."""
from __future__ import annotations

import logging
import time
from typing import Optional

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

import config
from handlers.common import NO_PREVIEW, get_db, get_lang, guard, is_admin, respond
from keyboards.menus import (
    REELS_PAGE_SIZE,
    TARGETS,
    cancel_kb,
    delete_confirm_kb,
    home_kb,
    reel_detail_kb,
    reels_list_kb,
    target_kb,
    total_pages,
)
from services.instagram import fetch_reel_info, parse_reel_url
from texts import t
from utils import esc, fmt_num, parse_count, progress_bar, reel_progress

log = logging.getLogger(__name__)

MAX_VIEWS_INPUT = 10_000_000_000


# ------------------------------------------------------------------ helpers
def build_reel_text(lang: str, reel: dict) -> str:
    p = reel_progress(reel)
    title_line = t(lang, "reel_title_line", title=esc(reel["title"])) if reel.get("title") else ""
    text = t(
        lang,
        "reel_card",
        code=esc(reel["shortcode"]),
        title_line=title_line,
        url=esc(reel["url"]),
        author=esc(reel["author"] or t(lang, "unknown")),
        current=fmt_num(p["current"]),
        source=t(lang, f"src_{reel['views_source']}"),
        target=fmt_num(p["target"]) if p["target"] else t(lang, "not_set"),
        remaining=fmt_num(p["remaining"]) if p["target"] else "—",
        bar=progress_bar(p["pct"]),
        pct=f"{p['pct']:.1f}",
        status=t(lang, f"status_{p['status']}"),
    )
    if reel["views_source"] == "none":
        text += "\n\n" + t(lang, "note_no_views")
    if p["status"] == "completed":
        text += "\n\n" + t(lang, "completed_congrats")
    return text


async def _owned_reel(context: ContextTypes.DEFAULT_TYPE, user_id: int, reel_id: int) -> Optional[dict]:
    reel = await get_db(context).get_reel(reel_id)
    if reel and reel["user_id"] == user_id:
        return reel
    return None


async def _limit_reached(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> Optional[int]:
    """Return the limit number if the user has hit it, else None. Admins are exempt."""
    if is_admin(user_id):
        return None
    db = get_db(context)
    try:
        limit = int(await db.get_setting("max_reels", str(config.MAX_REELS_PER_USER)))
    except ValueError:
        limit = config.MAX_REELS_PER_USER
    return limit if await db.count_reels(user_id) >= limit else None


async def show_reel(update: Update, context: ContextTypes.DEFAULT_TYPE, reel: dict, prefix: str = "") -> None:
    lang = get_lang(context)
    text = (prefix + "\n\n" if prefix else "") + build_reel_text(lang, reel)
    await respond(update, context, text, reel_detail_kb(lang, reel))


# ------------------------------------------------------------------ add flow
@guard()
async def add_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    limit = await _limit_reached(context, update.effective_user.id)
    if limit is not None:
        await respond(update, context, t(lang, "limit_reached", limit=limit), home_kb(lang))
        return
    context.user_data["state"] = "await_url"
    await respond(update, context, t(lang, "ask_url"), cancel_kb(lang))


async def handle_url_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Called by the text router (state=await_url, or when a bare link is sent)."""
    lang = get_lang(context)
    message = update.effective_message
    user = update.effective_user
    parsed = parse_reel_url(message.text or "")
    if not parsed:
        await message.reply_html(t(lang, "invalid_url"), reply_markup=cancel_kb(lang))
        return

    context.user_data.pop("state", None)
    code, url = parsed
    db = get_db(context)

    existing = await db.get_reel_by_shortcode(user.id, code)
    if existing:
        await message.reply_html(
            t(lang, "duplicate") + "\n\n" + build_reel_text(lang, existing),
            reply_markup=reel_detail_kb(lang, existing),
            link_preview_options=NO_PREVIEW,
        )
        return

    limit = await _limit_reached(context, user.id)
    if limit is not None:
        await message.reply_html(t(lang, "limit_reached", limit=limit), reply_markup=home_kb(lang))
        return

    waiting = await message.reply_html(t(lang, "fetching"))
    info = await fetch_reel_info(url, code)
    reel_id = await db.add_reel(
        user.id,
        url,
        code,
        info.author,
        info.title,
        info.views or 0,
        "auto" if info.views is not None else "none",
    )
    await db.log_activity(user.id, "reel_added", code)
    reel = await db.get_reel(reel_id)

    text = t(lang, "reel_added") + "\n\n" + build_reel_text(lang, reel) + "\n\n" + t(lang, "choose_target")
    await waiting.edit_text(
        text,
        parse_mode=ParseMode.HTML,
        reply_markup=target_kb(lang, reel_id),
        link_preview_options=NO_PREVIEW,
    )


# ------------------------------------------------------------- target flow
@guard()
async def target_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    user = update.effective_user
    _, rid, value = update.callback_query.data.split(":")
    reel = await _owned_reel(context, user.id, int(rid))
    if not reel:
        await respond(update, context, t(lang, "not_found"), home_kb(lang))
        return

    if value == "custom":
        context.user_data["state"] = "await_custom_target"
        context.user_data["target_reel"] = reel["id"]
        text = t(
            lang,
            "ask_custom",
            min=fmt_num(config.MIN_CUSTOM_TARGET),
            max=fmt_num(config.MAX_CUSTOM_TARGET),
        )
        await respond(update, context, text, cancel_kb(lang))
        return

    target = int(value)
    if target not in TARGETS:
        return
    await _apply_target(update, context, reel, target)


async def _apply_target(update: Update, context: ContextTypes.DEFAULT_TYPE, reel: dict, target: int) -> None:
    lang = get_lang(context)
    db = get_db(context)
    await db.set_target(reel["id"], target)
    await db.log_activity(reel["user_id"], "target_set", f"{reel['shortcode']} → {target}")
    fresh = await db.get_reel(reel["id"])
    await show_reel(update, context, fresh, t(lang, "target_set", target=fmt_num(target)))


async def handle_custom_target(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    user = update.effective_user
    value = parse_count(update.effective_message.text or "")
    if value is None:
        await update.effective_message.reply_html(t(lang, "invalid_number"), reply_markup=cancel_kb(lang))
        return
    if not (config.MIN_CUSTOM_TARGET <= value <= config.MAX_CUSTOM_TARGET):
        await update.effective_message.reply_html(
            t(lang, "out_of_range", min=fmt_num(config.MIN_CUSTOM_TARGET), max=fmt_num(config.MAX_CUSTOM_TARGET)),
            reply_markup=cancel_kb(lang),
        )
        return

    reel = await _owned_reel(context, user.id, context.user_data.get("target_reel", 0))
    context.user_data.pop("state", None)
    context.user_data.pop("target_reel", None)
    if not reel:
        await update.effective_message.reply_html(t(lang, "not_found"), reply_markup=home_kb(lang))
        return
    await _apply_target(update, context, reel, value)


# --------------------------------------------------------------- list / view
@guard()
async def my_reels(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    user = update.effective_user
    context.user_data.pop("state", None)
    data = update.callback_query.data if update.callback_query else ""
    page = int(data.rsplit(":", 1)[1]) if data.startswith("reels:page:") else 0

    db = get_db(context)
    count = await db.count_reels(user.id)
    if count == 0:
        await respond(update, context, t(lang, "no_reels"), reels_list_kb(lang, [], 0, 1))
        return
    pages = total_pages(count, REELS_PAGE_SIZE)
    page = max(0, min(page, pages - 1))
    reels = await db.list_reels(user.id, page * REELS_PAGE_SIZE, REELS_PAGE_SIZE)
    await respond(
        update,
        context,
        t(lang, "reels_title", page=page + 1, pages=pages),
        reels_list_kb(lang, reels, page, pages),
    )


@guard()
async def reel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles reel:<view|refresh|views|target|del|delok>:<id>."""
    lang = get_lang(context)
    user = update.effective_user
    query = update.callback_query
    _, action, rid = query.data.split(":")
    reel = await _owned_reel(context, user.id, int(rid))
    if not reel:
        await respond(update, context, t(lang, "not_found"), home_kb(lang))
        return
    db = get_db(context)
    context.user_data.pop("state", None)

    if action == "view":
        await show_reel(update, context, reel)

    elif action == "refresh":
        cooldowns: dict = context.application.bot_data.setdefault("refresh_cooldowns", {})
        wait = config.REFRESH_COOLDOWN - (time.monotonic() - cooldowns.get(reel["id"], -1e9))
        if wait > 0:
            await query.answer(t(lang, "cooldown", seconds=int(wait) + 1), show_alert=True)
            return
        cooldowns[reel["id"]] = time.monotonic()
        await query.answer(t(lang, "fetching_short"))
        info = await fetch_reel_info(reel["url"], reel["shortcode"])
        if info.views is not None:
            await db.update_views(reel["id"], info.views, "auto")
            await db.log_activity(user.id, "views_updated", f"{reel['shortcode']} = {info.views}")
            prefix = t(lang, "views_refreshed")
        else:
            prefix = t(lang, "views_unavailable")
        await show_reel(update, context, await db.get_reel(reel["id"]), prefix)

    elif action == "views":
        context.user_data["state"] = "await_views"
        context.user_data["views_reel"] = reel["id"]
        await respond(update, context, t(lang, "ask_views"), cancel_kb(lang))

    elif action == "target":
        await respond(update, context, t(lang, "choose_target"), target_kb(lang, reel["id"]))

    elif action == "del":
        await respond(update, context, t(lang, "confirm_delete"), delete_confirm_kb(lang, reel["id"]))

    elif action == "delok":
        await db.delete_reel(reel["id"])
        await db.log_activity(user.id, "reel_deleted", reel["shortcode"])
        await respond(update, context, t(lang, "deleted"), reels_list_kb(lang, [], 0, 1))


async def handle_views_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    user = update.effective_user
    message = update.effective_message
    value = parse_count(message.text or "")
    if value is None or value > MAX_VIEWS_INPUT:
        await message.reply_html(t(lang, "invalid_number"), reply_markup=cancel_kb(lang))
        return

    reel = await _owned_reel(context, user.id, context.user_data.get("views_reel", 0))
    context.user_data.pop("state", None)
    context.user_data.pop("views_reel", None)
    if not reel:
        await message.reply_html(t(lang, "not_found"), reply_markup=home_kb(lang))
        return

    db = get_db(context)
    await db.update_views(reel["id"], value, "manual")
    await db.log_activity(user.id, "views_updated", f"{reel['shortcode']} = {value}")
    await show_reel(update, context, await db.get_reel(reel["id"]), t(lang, "views_updated"))

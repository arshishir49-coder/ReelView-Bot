"""User dashboard: totals, completed/pending targets and activity history."""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from handlers.common import get_db, get_lang, guard, respond
from keyboards.menus import dashboard_kb, history_kb
from texts import t
from utils import esc, fmt_num, short_time


@guard()
async def user_dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    user = update.effective_user
    context.user_data.pop("state", None)
    db = get_db(context)
    stats = await db.user_stats(user.id)
    row = await db.get_user(user.id) or {}
    text = t(
        lang,
        "dashboard",
        total=fmt_num(stats["total"]),
        completed=fmt_num(stats["completed"]),
        pending=fmt_num(stats["pending"]),
        views=fmt_num(stats["views"]),
        joined=short_time(row.get("joined_at")),
    )
    await respond(update, context, text, dashboard_kb(lang))


@guard()
async def history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = get_lang(context)
    user = update.effective_user
    db = get_db(context)
    rows = await db.list_activity(user.id, limit=12)
    if rows:
        lines = []
        for r in rows:
            label = t(lang, f"act_{r['action']}")
            detail = f" — <code>{esc(r['details'])}</code>" if r["details"] else ""
            lines.append(f"• {esc(r['created_at'][5:16])} · {label}{detail}")
        items = "\n".join(lines)
    else:
        items = t(lang, "history_empty")
    await respond(update, context, t(lang, "history_title", items=items), history_kb(lang))

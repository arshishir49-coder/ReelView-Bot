"""Inline keyboards. Every function returns an InlineKeyboardMarkup."""
from __future__ import annotations

from math import ceil
from typing import Sequence

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup as Markup
from telegram import KeyboardButton, ReplyKeyboardMarkup

from texts import t
from utils import fmt_num, reel_progress

TARGETS = (1_000, 5_000, 10_000, 50_000, 100_000)
REELS_PAGE_SIZE = 6
USERS_PAGE_SIZE = 8


def total_pages(count: int, size: int) -> int:
    return max(1, ceil(count / size))


# ----------------------------------------------------------------- general
def language_kb() -> Markup:
    return Markup([[Btn("🇧🇩 বাংলা", callback_data="lang:bn"), Btn("🇬🇧 English", callback_data="lang:en")]])


def main_menu(lang: str, admin: bool = False) -> ReplyKeyboardMarkup:
    """Persistent keyboard shown in the typing area (not under a message)."""
    rows = [
        [KeyboardButton(t(lang, "btn_add"))],
        [KeyboardButton(t(lang, "btn_my_reels")), KeyboardButton(t(lang, "btn_dashboard"))],
        [KeyboardButton(t(lang, "btn_language")), KeyboardButton(t(lang, "btn_help"))],
    ]
    if admin:
        rows.append([KeyboardButton(t(lang, "btn_admin"))])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True, is_persistent=True)


def home_kb(lang: str) -> Markup:
    return Markup([[Btn(t(lang, "btn_home"), callback_data="menu:main")]])


def cancel_kb(lang: str) -> Markup:
    return Markup([[Btn(t(lang, "btn_cancel"), callback_data="menu:main")]])


# ------------------------------------------------------------------- reels
def target_kb(lang: str, reel_id: int) -> Markup:
    labels = [
        Btn(t(lang, "btn_views", n=fmt_num(v)), callback_data=f"target:{reel_id}:{v}") for v in TARGETS
    ]
    rows = [labels[0:2], labels[2:4], [labels[4], Btn(t(lang, "btn_custom"), callback_data=f"target:{reel_id}:custom")]]
    rows.append([Btn(t(lang, "btn_back"), callback_data=f"reel:view:{reel_id}")])
    return Markup(rows)


def reels_list_kb(lang: str, reels: Sequence[dict], page: int, pages: int) -> Markup:
    rows = []
    for reel in reels:
        p = reel_progress(reel)
        icon = {"completed": "✅", "pending": "⏳", "no_target": "⚪"}[p["status"]]
        label = f"{icon} {reel['shortcode'][:12]} · {p['pct']:.0f}%"
        rows.append([Btn(label, callback_data=f"reel:view:{reel['id']}")])
    nav = []
    if page > 0:
        nav.append(Btn("◀️", callback_data=f"reels:page:{page - 1}"))
    nav.append(Btn(f"{page + 1}/{pages}", callback_data="reels:page:%d" % page))
    if page < pages - 1:
        nav.append(Btn("▶️", callback_data=f"reels:page:{page + 1}"))
    if pages > 1:
        rows.append(nav)
    rows.append([Btn(t(lang, "btn_add"), callback_data="menu:add")])
    rows.append([Btn(t(lang, "btn_home"), callback_data="menu:main")])
    return Markup(rows)


def reel_detail_kb(lang: str, reel: dict) -> Markup:
    rid = reel["id"]
    return Markup(
        [
            [
                Btn(t(lang, "btn_refresh"), callback_data=f"reel:refresh:{rid}"),
                Btn(t(lang, "btn_set_views"), callback_data=f"reel:views:{rid}"),
            ],
            [
                Btn(t(lang, "btn_change_target"), callback_data=f"reel:target:{rid}"),
                Btn(t(lang, "btn_delete"), callback_data=f"reel:del:{rid}"),
            ],
            [Btn(t(lang, "btn_open"), url=reel["url"])],
            [
                Btn(t(lang, "btn_back"), callback_data="reels:page:0"),
                Btn(t(lang, "btn_home"), callback_data="menu:main"),
            ],
        ]
    )


def delete_confirm_kb(lang: str, reel_id: int) -> Markup:
    return Markup(
        [
            [
                Btn(t(lang, "btn_confirm_delete"), callback_data=f"reel:delok:{reel_id}"),
                Btn(t(lang, "btn_cancel"), callback_data=f"reel:view:{reel_id}"),
            ]
        ]
    )


# --------------------------------------------------------------- dashboard
def dashboard_kb(lang: str) -> Markup:
    return Markup(
        [
            [
                Btn(t(lang, "btn_my_reels"), callback_data="menu:myreels"),
                Btn(t(lang, "btn_history"), callback_data="dash:history"),
            ],
            [Btn(t(lang, "btn_home"), callback_data="menu:main")],
        ]
    )


def history_kb(lang: str) -> Markup:
    return Markup(
        [
            [Btn(t(lang, "btn_dashboard"), callback_data="menu:dashboard")],
            [Btn(t(lang, "btn_home"), callback_data="menu:main")],
        ]
    )


# ------------------------------------------------------------------- admin
def admin_menu_kb(lang: str) -> Markup:
    return Markup(
        [
            [
                Btn(t(lang, "btn_a_stats"), callback_data="adm:stats"),
                Btn(t(lang, "btn_a_users"), callback_data="adm:users:0"),
            ],
            [
                Btn(t(lang, "btn_a_settings"), callback_data="adm:settings"),
                Btn(t(lang, "btn_a_broadcast"), callback_data="adm:bc"),
            ],
            [Btn(t(lang, "btn_a_find"), callback_data="adm:find")],
            [Btn(t(lang, "btn_home"), callback_data="menu:main")],
        ]
    )


def admin_back_kb(lang: str) -> Markup:
    return Markup([[Btn(t(lang, "btn_back"), callback_data="adm:home")]])


def admin_users_kb(lang: str, users: Sequence[dict], page: int, pages: int) -> Markup:
    rows = []
    for u in users:
        icon = "🚫" if u["is_banned"] else "👤"
        name = (u.get("first_name") or u.get("username") or "user")[:18]
        rows.append([Btn(f"{icon} {name} · {u['user_id']}", callback_data=f"adm:user:{u['user_id']}")])
    nav = []
    if page > 0:
        nav.append(Btn("◀️", callback_data=f"adm:users:{page - 1}"))
    nav.append(Btn(f"{page + 1}/{pages}", callback_data=f"adm:users:{page}"))
    if page < pages - 1:
        nav.append(Btn("▶️", callback_data=f"adm:users:{page + 1}"))
    if pages > 1:
        rows.append(nav)
    rows.append([Btn(t(lang, "btn_back"), callback_data="adm:home")])
    return Markup(rows)


def admin_user_kb(lang: str, user_id: int, banned: bool) -> Markup:
    action = (
        Btn(t(lang, "btn_unban"), callback_data=f"adm:unban:{user_id}")
        if banned
        else Btn(t(lang, "btn_ban"), callback_data=f"adm:ban:{user_id}")
    )
    return Markup([[action], [Btn(t(lang, "btn_back"), callback_data="adm:users:0")]])


def admin_settings_kb(lang: str) -> Markup:
    return Markup(
        [
            [Btn(t(lang, "btn_maint"), callback_data="adm:maint")],
            [Btn(t(lang, "btn_maxreels"), callback_data="adm:maxreels")],
            [Btn(t(lang, "btn_back"), callback_data="adm:home")],
        ]
    )


def broadcast_confirm_kb(lang: str) -> Markup:
    return Markup(
        [
            [
                Btn(t(lang, "btn_send"), callback_data="adm:bcgo"),
                Btn(t(lang, "btn_cancel"), callback_data="adm:bcno"),
            ]
        ]
    )

"""SQLite storage layer.

Uses the standard-library `sqlite3` module. Every call runs in a worker thread
(`asyncio.to_thread`) behind a lock, so the bot's event loop never blocks.
"""
from __future__ import annotations

import asyncio
import logging
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import config

log = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id     INTEGER PRIMARY KEY,
    username    TEXT,
    first_name  TEXT,
    language    TEXT    NOT NULL DEFAULT 'bn',
    is_banned   INTEGER NOT NULL DEFAULT 0,
    joined_at   TEXT    NOT NULL,
    last_active TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS reels (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    url           TEXT    NOT NULL,
    shortcode     TEXT    NOT NULL,
    author        TEXT,
    title         TEXT,
    current_views INTEGER NOT NULL DEFAULT 0,
    views_source  TEXT    NOT NULL DEFAULT 'none',   -- auto | manual | none
    target_views  INTEGER NOT NULL DEFAULT 0,
    completed_at  TEXT,
    created_at    TEXT    NOT NULL,
    updated_at    TEXT    NOT NULL,
    UNIQUE (user_id, shortcode),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS activity (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    action     TEXT    NOT NULL,
    details    TEXT,
    created_at TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_reels_user     ON reels(user_id);
CREATE INDEX IF NOT EXISTS idx_activity_user  ON activity(user_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_activity_time  ON activity(created_at);
CREATE INDEX IF NOT EXISTS idx_users_active   ON users(last_active);
"""


class Database:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self._conn: Optional[sqlite3.Connection] = None
        self._lock = threading.Lock()

    # ------------------------------------------------------------ plumbing
    def _connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            conn.execute("PRAGMA journal_mode = WAL")
        except sqlite3.DatabaseError:  # some file systems do not support WAL
            pass
        conn.executescript(SCHEMA)
        conn.commit()
        return conn

    async def init(self) -> None:
        self._conn = await asyncio.to_thread(self._connect)
        await self._q(
            "INSERT OR IGNORE INTO settings(key, value) VALUES ('maintenance', '0')", mode="write"
        )
        await self._q(
            "INSERT OR IGNORE INTO settings(key, value) VALUES ('max_reels', ?)",
            (str(config.MAX_REELS_PER_USER),),
            mode="write",
        )
        log.info("Database ready at %s", self.path)

    async def close(self) -> None:
        if self._conn is not None:
            await asyncio.to_thread(self._conn.close)
            self._conn = None

    def _run(self, sql: str, params: tuple, mode: str) -> Any:
        assert self._conn is not None, "Database.init() was not called"
        with self._lock:
            try:
                cur = self._conn.execute(sql, params)
                if mode == "one":
                    row = cur.fetchone()
                    return dict(row) if row else None
                if mode == "all":
                    return [dict(r) for r in cur.fetchall()]
                if mode == "scalar":
                    row = cur.fetchone()
                    return row[0] if row else None
                self._conn.commit()
                return cur.lastrowid if mode == "insert" else cur.rowcount
            except sqlite3.Error:
                self._conn.rollback()
                raise

    async def _q(self, sql: str, params: tuple = (), mode: str = "all") -> Any:
        return await asyncio.to_thread(self._run, sql, params, mode)

    # --------------------------------------------------------------- users
    async def upsert_user(self, user_id: int, username: Optional[str], first_name: Optional[str]) -> bool:
        """Create the user or refresh activity. Returns True when newly created."""
        now = _now()
        created = await self._q(
            "INSERT OR IGNORE INTO users (user_id, username, first_name, language, joined_at, last_active) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, username, first_name, config.DEFAULT_LANGUAGE, now, now),
            mode="write",
        )
        if created:
            return True
        await self._q(
            "UPDATE users SET username = ?, first_name = ?, last_active = ? WHERE user_id = ?",
            (username, first_name, now, user_id),
            mode="write",
        )
        return False

    async def get_user(self, user_id: int) -> Optional[dict]:
        return await self._q("SELECT * FROM users WHERE user_id = ?", (user_id,), "one")

    async def set_language(self, user_id: int, lang: str) -> None:
        await self._q("UPDATE users SET language = ? WHERE user_id = ?", (lang, user_id), "write")

    async def set_banned(self, user_id: int, banned: bool) -> None:
        await self._q("UPDATE users SET is_banned = ? WHERE user_id = ?", (1 if banned else 0, user_id), "write")

    async def list_users(self, offset: int, limit: int) -> list[dict]:
        return await self._q(
            "SELECT u.*, (SELECT COUNT(*) FROM reels r WHERE r.user_id = u.user_id) AS reel_count "
            "FROM users u ORDER BY u.joined_at DESC, u.user_id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        )

    async def count_users(self) -> int:
        return await self._q("SELECT COUNT(*) FROM users", mode="scalar")

    async def all_user_ids(self) -> list[int]:
        rows = await self._q("SELECT user_id FROM users WHERE is_banned = 0")
        return [r["user_id"] for r in rows]

    # --------------------------------------------------------------- reels
    async def add_reel(
        self,
        user_id: int,
        url: str,
        shortcode: str,
        author: Optional[str],
        title: Optional[str],
        views: int,
        source: str,
    ) -> int:
        now = _now()
        return await self._q(
            "INSERT INTO reels (user_id, url, shortcode, author, title, current_views, views_source, "
            "created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (user_id, url, shortcode, author, title, views, source, now, now),
            mode="insert",
        )

    async def get_reel(self, reel_id: int) -> Optional[dict]:
        return await self._q("SELECT * FROM reels WHERE id = ?", (reel_id,), "one")

    async def get_reel_by_shortcode(self, user_id: int, shortcode: str) -> Optional[dict]:
        return await self._q(
            "SELECT * FROM reels WHERE user_id = ? AND shortcode = ?", (user_id, shortcode), "one"
        )

    async def list_reels(self, user_id: int, offset: int, limit: int) -> list[dict]:
        return await self._q(
            "SELECT * FROM reels WHERE user_id = ? ORDER BY id DESC LIMIT ? OFFSET ?",
            (user_id, limit, offset),
        )

    async def count_reels(self, user_id: int) -> int:
        return await self._q("SELECT COUNT(*) FROM reels WHERE user_id = ?", (user_id,), "scalar")

    async def set_target(self, reel_id: int, target: int) -> None:
        reel = await self.get_reel(reel_id)
        if not reel:
            return
        done = target > 0 and reel["current_views"] >= target
        completed_at = (reel["completed_at"] or _now()) if done else None
        await self._q(
            "UPDATE reels SET target_views = ?, completed_at = ?, updated_at = ? WHERE id = ?",
            (target, completed_at, _now(), reel_id),
            "write",
        )

    async def update_views(self, reel_id: int, views: int, source: str) -> None:
        reel = await self.get_reel(reel_id)
        if not reel:
            return
        target = reel["target_views"]
        done = target > 0 and views >= target
        completed_at = (reel["completed_at"] or _now()) if done else None
        await self._q(
            "UPDATE reels SET current_views = ?, views_source = ?, completed_at = ?, updated_at = ? "
            "WHERE id = ?",
            (views, source, completed_at, _now(), reel_id),
            "write",
        )

    async def delete_reel(self, reel_id: int) -> None:
        await self._q("DELETE FROM reels WHERE id = ?", (reel_id,), "write")

    async def user_stats(self, user_id: int) -> dict:
        total = await self.count_reels(user_id)
        completed = await self._q(
            "SELECT COUNT(*) FROM reels WHERE user_id = ? AND target_views > 0 AND current_views >= target_views",
            (user_id,),
            "scalar",
        )
        views = await self._q(
            "SELECT COALESCE(SUM(current_views), 0) FROM reels WHERE user_id = ?", (user_id,), "scalar"
        )
        return {"total": total, "completed": completed, "pending": total - completed, "views": views}

    # ------------------------------------------------------------ activity
    async def log_activity(self, user_id: int, action: str, details: str = "") -> None:
        await self._q(
            "INSERT INTO activity (user_id, action, details, created_at) VALUES (?, ?, ?, ?)",
            (user_id, action, details[:200], _now()),
            "write",
        )

    async def list_activity(self, user_id: int, limit: int = 10) -> list[dict]:
        return await self._q(
            "SELECT * FROM activity WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit)
        )

    # ------------------------------------------------------------ settings
    async def get_setting(self, key: str, default: str = "") -> str:
        value = await self._q("SELECT value FROM settings WHERE key = ?", (key,), "scalar")
        return value if value is not None else default

    async def set_setting(self, key: str, value: str) -> None:
        await self._q(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
            "write",
        )

    # --------------------------------------------------------------- admin
    async def global_stats(self) -> dict:
        now = datetime.now(timezone.utc)
        week_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        today = now.strftime("%Y-%m-%d 00:00:00")
        q = self._q
        return {
            "total_users": await q("SELECT COUNT(*) FROM users", mode="scalar"),
            "active_users": await q("SELECT COUNT(*) FROM users WHERE last_active >= ?", (week_ago,), "scalar"),
            "new_today": await q("SELECT COUNT(*) FROM users WHERE joined_at >= ?", (today,), "scalar"),
            "banned_users": await q("SELECT COUNT(*) FROM users WHERE is_banned = 1", mode="scalar"),
            "total_reels": await q("SELECT COUNT(*) FROM reels", mode="scalar"),
            "completed_reels": await q(
                "SELECT COUNT(*) FROM reels WHERE target_views > 0 AND current_views >= target_views",
                mode="scalar",
            ),
            "activity_today": await q("SELECT COUNT(*) FROM activity WHERE created_at >= ?", (today,), "scalar"),
        }

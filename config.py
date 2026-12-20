"""Central configuration for ReelView Bot.

All secrets and tunable values come from environment variables
(or from a local `.env` file). Never hard-code your bot token.
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# python-dotenv is optional: if it is missing we simply use real env vars.
try:
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:  # pragma: no cover
    pass


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def _float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def _parse_ids(raw: str) -> frozenset[int]:
    ids: set[int] = set()
    for part in raw.replace(" ", "").split(","):
        if part.isdigit():
            ids.add(int(part))
    return frozenset(ids)


# --- Required -------------------------------------------------------------
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "").strip()

# Comma separated Telegram user IDs, e.g. "123456789,987654321"
ADMIN_IDS: frozenset[int] = _parse_ids(os.getenv("ADMIN_IDS", ""))

# --- Optional -------------------------------------------------------------
DB_PATH: str = os.getenv("DB_PATH", str(BASE_DIR / "data" / "reelview.db"))
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_DIR: Path = Path(os.getenv("LOG_DIR", str(BASE_DIR / "logs")))

_lang = os.getenv("DEFAULT_LANGUAGE", "bn").strip().lower()
DEFAULT_LANGUAGE: str = _lang if _lang in ("bn", "en") else "bn"

# Default for the admin-editable "max reels per user" setting
MAX_REELS_PER_USER: int = _int("MAX_REELS_PER_USER", 20)

# Minimum seconds between two refreshes of the same Reel (be polite to Instagram)
REFRESH_COOLDOWN: int = _int("REFRESH_COOLDOWN_SECONDS", 30)

# HTTP timeout (seconds) when reading a public Reel page
REQUEST_TIMEOUT: float = _float("REQUEST_TIMEOUT", 10.0)

# Custom target limits
MIN_CUSTOM_TARGET: int = 100
MAX_CUSTOM_TARGET: int = 100_000_000


def validate() -> None:
    """Stop early with a friendly message when the token is missing."""
    if not BOT_TOKEN or ":" not in BOT_TOKEN:
        raise SystemExit(
            "❌ BOT_TOKEN is missing or invalid.\n"
            "   1) Copy .env.example to .env\n"
            "   2) Put the token from @BotFather after BOT_TOKEN="
        )

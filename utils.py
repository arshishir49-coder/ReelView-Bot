"""Small shared helpers (formatting, number parsing, progress maths)."""
from __future__ import annotations

import html
import re
from typing import Any, Mapping, Optional

_BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
_COUNT_RE = re.compile(r"(\d+(?:\.\d+)?)([km]?)")


def esc(value: Any) -> str:
    """HTML-escape any value so it is safe inside Telegram HTML messages."""
    return html.escape(str(value), quote=False)


def fmt_num(value: Any) -> str:
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return "0"


def parse_count(text: str) -> Optional[int]:
    """Parse '1,520', '1.5k', '2M' or Bangla digits into an int. None if invalid."""
    if not text:
        return None
    s = text.strip().lower().translate(_BN_DIGITS)
    s = s.replace(",", "").replace("_", "").replace(" ", "")
    match = _COUNT_RE.fullmatch(s)
    if not match:
        return None
    number = float(match.group(1))
    multiplier = {"": 1, "k": 1_000, "m": 1_000_000}[match.group(2)]
    return int(round(number * multiplier))


def progress_bar(pct: float, width: int = 12) -> str:
    pct = max(0.0, min(100.0, pct))
    filled = int(round(pct / 100 * width))
    return "█" * filled + "░" * (width - filled)


def reel_progress(reel: Mapping[str, Any]) -> dict:
    """Return current/target/remaining/pct/status for a reel row."""
    current = int(reel.get("current_views") or 0)
    target = int(reel.get("target_views") or 0)
    if target <= 0:
        return {"current": current, "target": 0, "remaining": 0, "pct": 0.0, "status": "no_target"}
    pct = min(100.0, round(current / target * 100, 1))
    return {
        "current": current,
        "target": target,
        "remaining": max(0, target - current),
        "pct": pct,
        "status": "completed" if current >= target else "pending",
    }


def short_time(value: Optional[str]) -> str:
    """'2026-12-20 17:45:10' -> '2026-12-20 17:45 UTC'."""
    if not value:
        return "—"
    return f"{value[:16]} UTC"

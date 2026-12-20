"""Instagram helper: URL validation + reading *publicly available* Reel info.

IMPORTANT — what this module does NOT do:
  * it never logs in, never uses cookies, tokens or private APIs;
  * it never tries to bypass login walls, rate limits or any security;
  * it never creates views or interacts with the Reel in any way.

It only requests the same public page any visitor can open and reads the
standard <meta> tags / public counters when Instagram includes them. Very often
Instagram shows a login wall instead — then no view count is available and the
bot asks the owner to type the number from their own Instagram Insights.
"""
from __future__ import annotations

import html
import logging
import re
from dataclasses import dataclass
from typing import Optional

import httpx

import config
from utils import parse_count

log = logging.getLogger(__name__)

# https://www.instagram.com/reel/CODE/   |  /reels/CODE/  |  /tv/CODE/  |  /username/reel/CODE/
_URL_RE = re.compile(
    r"^(?:https?://)?(?:www\.|m\.)?instagram\.com/(?:[A-Za-z0-9_.]+/)?(?:reel|reels|tv)/"
    r"([A-Za-z0-9_-]{5,30})/?(?:[?#].*)?$",
    re.IGNORECASE,
)

_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ReelViewBot/1.0)",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}

_META_TAG_RE = re.compile(r"<meta\s+([^>]+?)/?>", re.IGNORECASE)
_ATTR_RE = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')
_JSON_VIEWS_RE = re.compile(r'"(?:video_view_count|play_count|video_play_count)"\s*:\s*(\d+)')
_TEXT_VIEWS_RE = re.compile(r"([\d][\d.,]*\s?[KkMm]?)\s+(?:views|plays)\b", re.IGNORECASE)
_AUTHOR_FROM_TITLE_RE = re.compile(r"^(.+?)\s+on\s+Instagram", re.IGNORECASE)
_AUTHOR_FROM_DESC_RE = re.compile(r"-\s+([A-Za-z0-9_.]{1,30})\s+on\s+", re.IGNORECASE)


@dataclass
class ReelInfo:
    shortcode: str
    url: str
    accessible: bool = False          # did we get a readable public page?
    author: Optional[str] = None
    title: Optional[str] = None
    views: Optional[int] = None       # None -> not publicly available
    thumbnail: Optional[str] = None


def parse_reel_url(text: str) -> Optional[tuple[str, str]]:
    """Validate a Reel link. Returns (shortcode, normalised_url) or None."""
    text = (text or "").strip()
    if not text or len(text) > 300 or any(ch.isspace() for ch in text):
        return None
    match = _URL_RE.match(text)
    if not match:
        return None
    code = match.group(1)
    return code, f"https://www.instagram.com/reel/{code}/"


def _meta(body: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for tag in _META_TAG_RE.finditer(body):
        attrs = dict(_ATTR_RE.findall(tag.group(1)))
        key = attrs.get("property") or attrs.get("name")
        if key and "content" in attrs and key not in result:
            result[key.lower()] = html.unescape(attrs["content"]).strip()
    return result


def _extract_views(body: str, meta: dict[str, str]) -> Optional[int]:
    match = _JSON_VIEWS_RE.search(body)
    if match:
        return int(match.group(1))
    description = meta.get("og:description", "")
    match = _TEXT_VIEWS_RE.search(description)
    if match:
        return parse_count(match.group(1))
    return None


def _clean(text: Optional[str], limit: int = 120) -> Optional[str]:
    if not text:
        return None
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit] + ("…" if len(text) > limit else "")


async def fetch_reel_info(url: str, shortcode: str) -> ReelInfo:
    """Read whatever public information Instagram exposes. Never raises."""
    info = ReelInfo(shortcode=shortcode, url=url)
    try:
        async with httpx.AsyncClient(
            timeout=config.REQUEST_TIMEOUT, follow_redirects=True, headers=_HEADERS
        ) as client:
            response = await client.get(url)
    except httpx.HTTPError as exc:
        log.warning("Could not reach Instagram for %s: %s", shortcode, exc)
        return info

    if response.status_code != 200 or "/accounts/login" in str(response.url):
        log.info("Public page not available for %s (HTTP %s)", shortcode, response.status_code)
        return info

    body = response.text[:600_000]
    meta = _meta(body)
    if not meta:
        return info

    info.accessible = True
    info.thumbnail = meta.get("og:image")
    info.views = _extract_views(body, meta)

    og_title = meta.get("og:title", "")
    author_match = _AUTHOR_FROM_TITLE_RE.match(og_title) or _AUTHOR_FROM_DESC_RE.search(
        meta.get("og:description", "")
    )
    if author_match:
        info.author = _clean(author_match.group(1), 40)

    # Prefer the caption that follows the first colon of the description
    description = meta.get("og:description", "")
    caption = description.split(":", 1)[1] if ":" in description else og_title
    info.title = _clean(caption.strip(' "“”'))
    return info

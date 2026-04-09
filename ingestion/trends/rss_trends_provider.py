"""
rss_trends_provider.py

Collects Google Trends daily trending topics for a country via the official
RSS feed at https://trends.google.com/trends/trendingsearches/daily/rss?geo=TR

This is the PRIMARY acquisition path for /trending data.
No Selenium, no UI interaction — pure HTTP + XML parsing.
Acquisition is GENERAL: all topics, no sport/football filter applied here.
"""
import time
import hashlib
from typing import List, Dict, Any

import feedparser
import requests
from core.utils.logger import get_logger

logger = get_logger(__name__)

RSS_URL = "https://trends.google.com/trends/trendingsearches/daily/rss?geo={geo}"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
}


def fetch_rss_trends(geo: str = "TR", limit: int = 50) -> List[Dict[str, Any]]:
    """
    Fetch general trending topics from the Google Trends RSS feed.

    Returns a list of raw-row dicts compatible with TrendNormalizer.
    Each row represents one trending topic (general — any category).

    Fields returned:
      title, volume, start, breakdown_items, explore_url, source, country
    """
    url = RSS_URL.format(geo=geo)
    logger.info(f"[rss_provider] Fetching {url}")

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except Exception as e:
        logger.error(f"[rss_provider] HTTP error: {e}")
        return []

    feed = feedparser.parse(resp.text)

    if feed.bozo:
        logger.warning(f"[rss_provider] feedparser bozo flag: {feed.bozo_exception}")

    entries = feed.entries
    logger.info(f"[rss_provider] RSS returned {len(entries)} entries")

    rows: List[Dict[str, Any]] = []
    for entry in entries[:limit]:
        title = _safe_get(entry, "title", "")
        volume = _extract_volume(entry)
        start  = _safe_get(entry, "published", "")
        breakdown_items = _extract_related_titles(entry)
        explore_url = _safe_get(entry, "link", "")

        if not title:
            continue

        row = {
            "title":           title,
            "volume":          volume,
            "score":           None,
            "change_label":    None,
            "start":           start,
            "end":             None,
            "breakdown":       "; ".join(breakdown_items),
            "breakdown_items": breakdown_items,
            "explore_url":     explore_url,
            "source":          "rss_trending",
            "country":         geo,
        }
        rows.append(row)

    logger.info(f"[rss_provider] Parsed {len(rows)} rows from RSS")
    return rows


# ── Helpers ───────────────────────────────────────────────────────────────────

def _safe_get(entry, key: str, default: str = "") -> str:
    val = getattr(entry, key, default)
    return (val or default).strip()


def _extract_volume(entry) -> str:
    """
    Google Trends RSS stores volume in a custom namespace tag:
      <ht:approx_traffic>500,000+</ht:approx_traffic>
    feedparser exposes this as entry.ht_approx_traffic.
    """
    for attr in ("ht_approx_traffic", "approx_traffic"):
        val = getattr(entry, attr, None)
        if val:
            return str(val).strip()
    # Fallback: look in tags
    tags = getattr(entry, "tags", [])
    for tag in tags:
        label = getattr(tag, "label", "") or ""
        if "+" in label or "K" in label or "M" in label:
            return label
    return ""


def _extract_related_titles(entry) -> List[str]:
    """
    Google Trends RSS embeds related articles in <item> sub-tags.
    feedparser exposes these as entry.ht_news_item_title list.
    """
    items = []
    # Primary namespace attribute
    news_items = getattr(entry, "ht_news_item_title", None)
    if news_items:
        if isinstance(news_items, list):
            items.extend([str(n) for n in news_items])
        else:
            items.append(str(news_items))
    # Also check summary for headline-style content
    summary = getattr(entry, "summary", "") or ""
    if summary and not items:
        # Extract text between <title> tags if summary is HTML
        import re
        found = re.findall(r"<title>(.*?)</title>", summary)
        items.extend([f.strip() for f in found if f.strip()])
    return items[:5]  # Cap at 5 related items

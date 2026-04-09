"""
match_state.py

Infers the state of a sports match (upcoming / live / finished / unknown)
from a combination of:
  1. Title keywords (strongest signal)
  2. Breakdown / related-query tags (secondary signal)
  3. Optional started_at timestamp (tertiary — not used if title/breakdown are conclusive)

DESIGN:
  Signals are organised as ordered lists.
  The first definitive signal found wins.
  finished > live > upcoming > unknown

BREAKDOWN AWARENESS:
  'Trend dökümü' from a Google Trends CSV is a semicolon-separated list of
  related queries. Pre-match queries like 'muhtemel 11', 'hangi kanalda',
  'önizleme', 'preview', 'lineup' strongly indicate an upcoming match.
"""

from typing import Optional
from core.utils.logger import get_logger

logger = get_logger(__name__)


class MatchState:

    # ── Finished signals (strongest negative — match is over) ─────────────────
    _FINISHED_TITLE = [
        "özet", "özeti", "sonucu", "kaç kaç", "kaç-kaç",
        "bitti", "highlights", "full match", "gol attı",
        "skoru", "skorlar", "final score",
    ]
    _FINISHED_BD = [
        "özet", "sonucu", "highlights", "match report",
        "gol özeti", "goller",
    ]

    # ── Live signals ──────────────────────────────────────────────────────────
    _LIVE_TITLE = [
        "canlı", "canli", "taraftarium", "selçuks", "selçuk sports",
        "live", "livestream", "live stream",
    ]
    _LIVE_BD = [
        "canlı izle", "canlı yayın", "taraftarium", "live stream",
    ]

    # ── Upcoming / pre-match signals ──────────────────────────────────────────
    _UPCOMING_TITLE = [
        "muhtemel 11", "kadrosu", "ilk 11",
        "saat kaçta", "hangi kanalda", "kanalda",
        "biletler", "önizleme", "preview",
        "upcoming", "lineup", "maç öncesi",
        "ne zaman oynanır", "ne zaman oynanacak",
    ]
    _UPCOMING_BD = [
        "muhtemel 11", "ilk 11", "kadro", "hangi kanalda",
        "önizleme", "preview", "bahis", "iddaa",
        "maç tahmini", "lineups", "lineup",
        "saat kaçta", "biletler", "beIN sports",
    ]

    @classmethod
    def infer(cls, title: str, breakdown: Optional[str] = None,
              started_at: Optional[str] = None) -> str:
        """
        Infer match state.

        Args:
            title:      Trend title
            breakdown:  Optional semicolon-delimited related queries
            started_at: Optional ISO8601 start timestamp from CSV 'Başlangıç'

        Returns: 'finished' | 'live' | 'upcoming' | 'unknown'
        """
        t = title.lower()
        bd = (breakdown or "").lower()

        # ── 1. Finished — title takes priority ────────────────────────────
        if any(sig in t for sig in cls._FINISHED_TITLE):
            return "finished"
        if breakdown and any(sig in bd for sig in cls._FINISHED_BD):
            return "finished"

        # ── 2. Live — title takes priority ────────────────────────────────
        if any(sig in t for sig in cls._LIVE_TITLE):
            return "live"
        if breakdown and any(sig in bd for sig in cls._LIVE_BD):
            return "live"

        # ── 3. Upcoming — title then breakdown ────────────────────────────
        if any(sig in t for sig in cls._UPCOMING_TITLE):
            return "upcoming"
        if breakdown and any(sig in bd for sig in cls._UPCOMING_BD):
            logger.debug(f"[match_state] 'upcoming' inferred from breakdown for: {title!r}")
            return "upcoming"

        # ── 4. Timestamp heuristic ────────────────────────────────────────
        # If the trend started within the last 6 hours AND no finished/live
        # signals are present, lean toward 'upcoming' for match-format titles.
        # This is a soft heuristic — only applied when ' - ' pattern is present.
        if started_at and " - " in title:
            try:
                from datetime import datetime, timezone, timedelta
                started = datetime.fromisoformat(started_at.replace("Z", "+00:00"))
                now     = datetime.now(timezone.utc)
                age_h   = (now - started).total_seconds() / 3600
                if age_h <= 8:
                    logger.debug(f"[match_state] 'upcoming' inferred from recency ({age_h:.1f}h old) for: {title!r}")
                    return "upcoming"
            except Exception:
                pass

        return "unknown"

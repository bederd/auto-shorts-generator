"""
csv_parser.py — Parses Google Trends exported CSV files.

The exported CSV from Google Trends (Turkish locale) uses these columns:
  Trendler       — the trend title/query
  Arama hacmi    — search volume label (e.g. "50K+", "100K+")
  Başlangıç      — start timestamp (ISO 8601)
  Sona erdi      — end timestamp (ISO 8601)
  Trend dökümü   — semicolon-separated related queries (breakdown)
  Keşfet bağlantısı — explore URL

English-locale exports use different column names; a fallback mapping is provided.
"""

import csv
import io
import os
from typing import List, Dict, Any, Optional
from core.utils.logger import get_logger

logger = get_logger(__name__)

# ── Column name mappings (Turkish primary, English fallback) ──────────────────

_TITLE_COLS     = ["Trendler", "title", "query", "Trend", "Sorgu"]
_VOLUME_COLS    = ["Arama hacmi", "volume", "search_volume", "searches"]
_START_COLS     = ["Başlangıç", "start", "startTime", "Start"]
_END_COLS       = ["Sona erdi", "end", "endTime", "End"]
_BREAKDOWN_COLS = ["Trend dökümü", "breakdown", "related_queries", "Related queries"]
_EXPLORE_COLS   = ["Keşfet bağlantısı", "explore", "link", "Explore link"]
# Explore-specific: Top/Rising queries columns
_SCORE_COLS     = ["Puan", "score", "value"]  # Top queries metric
_CHANGE_COLS    = ["Sorgu yüzdesi", "Yüzde", "Artış", "change", "growth", "breakthrough"] # Rising queries metric


def _resolve(row: Dict[str, str], candidates: List[str]) -> Optional[str]:
    """Return the first candidate column that exists in the row, or None."""
    for col in candidates:
        if col in row:
            val = row[col].strip()
            return val if val else None
    return None


def parse_csv_file(path: str, country: str = "TR", source: str = "google_trends_csv") -> List[Dict[str, Any]]:
    """
    Parse a downloaded Google Trends CSV and return a list of raw-row dicts
    compatible with TrendNormalizer.map_to_model().

    Returns an empty list (with log warning) on parse errors.
    Does NOT raise — callers must check for empty result.
    """
    if not os.path.exists(path):
        logger.error(f"[csv_parser] File not found: {path}")
        return []

    rows: List[Dict[str, Any]] = []

    try:
        with open(path, "r", encoding="utf-8-sig") as f:   # utf-8-sig strips BOM
            content = f.read()

        # Google Trends sometimes prepends a header block before the CSV table.
        # Find the first line that starts with a known title column.
        lines = content.splitlines()
        header_line_idx = None
        for i, line in enumerate(lines):
            for col in _TITLE_COLS:
                if line.startswith(col) or line.startswith(f'"{col}"'):
                    header_line_idx = i
                    break
            if header_line_idx is not None:
                break

        if header_line_idx is None:
            logger.error(f"[csv_parser] Could not find the header row in {path}. "
                         f"First line: {lines[0][:80]!r}")
            return []

        # Re-parse from the header line
        csv_body = "\n".join(lines[header_line_idx:])
        reader = csv.DictReader(io.StringIO(csv_body))

        for raw in reader:
            title = _resolve(raw, _TITLE_COLS)
            if not title:
                logger.debug(f"[csv_parser] Skipping empty title row: {dict(raw)}")
                continue

            breakdown_raw = _resolve(raw, _BREAKDOWN_COLS) or ""
            breakdown_items = [t.strip() for t in breakdown_raw.split(";") if t.strip()]

            volume = _resolve(raw, _VOLUME_COLS)
            score  = _resolve(raw, _SCORE_COLS)
            change = _resolve(raw, _CHANGE_COLS)

            row = {
                "title":           title,
                "volume":          volume,
                "score":           score,
                "change_label":    change,
                "start":           _resolve(raw, _START_COLS),
                "end":             _resolve(raw, _END_COLS),
                "breakdown":       breakdown_raw,
                "breakdown_items": breakdown_items,
                "explore_url":     _resolve(raw, _EXPLORE_COLS),
                "source":          source,
                "country":         country,
            }
            rows.append(row)

        logger.info(f"[csv_parser] Parsed {len(rows)} rows from {os.path.basename(path)}")

    except Exception as e:
        logger.error(f"[csv_parser] Failed to parse {path}: {e}")
        return []

    return rows


def detect_headers(path: str) -> List[str]:
    """
    Utility: return the header row of a CSV for diagnostic inspection.
    Does not raise.
    """
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            lines = f.readlines()
        for line in lines:
            stripped = line.strip()
            if stripped and "," in stripped:
                return [c.strip().strip('"') for c in stripped.split(",")]
    except Exception:
        pass
    return []

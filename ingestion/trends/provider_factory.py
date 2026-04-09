"""
provider_factory.py

Routes trend acquisition to the correct provider based on config or source key.

Priority order (per source):
  trending:         RSS (primary) → Selenium (fallback) → manual_csv
  explore_web:      pytrends (primary) → Selenium (fallback) → manual_csv
  explore_youtube:  pytrends (primary) → Selenium (fallback) → manual_csv

Each provider is tried in order; on failure, next is attempted.
Caller gets the first successful result with the source clearly labeled.
"""
from typing import List, Dict, Any, Optional
from core.utils.logger import get_logger

logger = get_logger(__name__)


def fetch_with_fallback(
    source: str,
    geo: str = "TR",
    limit: int = 20,
    allow_selenium: bool = True,
    allow_manual: bool = True,
) -> Dict[str, Any]:
    """
    Try providers in priority order for the given source.

    Returns:
      {
        "rows":    [...],
        "source":  "rss_trending" | "pytrends_web" | ...,
        "method":  "rss" | "pytrends" | "selenium" | "manual",
        "count":   int,
        "error":   None | str,
      }
    """
    rows: List[Dict[str, Any]] = []
    used_method = "none"
    last_error: Optional[str] = None

    if source == "trending":
        # 1. RSS (primary)
        try:
            from ingestion.trends.rss_trends_provider import fetch_rss_trends
            rows = fetch_rss_trends(geo=geo, limit=limit)
            if rows:
                used_method = "rss"
        except Exception as e:
            last_error = str(e)
            logger.warning(f"[factory] RSS failed for {source}: {e}")

        # 2. Selenium fallback
        if not rows and allow_selenium:
            try:
                from ingestion.trends.selenium_google_trends_provider import SeleniumGoogleTrendsProvider
                from app.config import load_config
                import os
                cfg = load_config("configs/base.yaml", "configs/local.yaml")
                cfg.selenium.enabled = True
                prov = SeleniumGoogleTrendsProvider(cfg)
                rows = prov.fetch_raw_trends(limit=limit, source="trending")
                if rows:
                    used_method = "selenium"
            except Exception as e:
                last_error = str(e)
                logger.warning(f"[factory] Selenium failed for {source}: {e}")

    elif source in ("explore_web", "explore_youtube"):
        # 1. pytrends (primary)
        gprop = "youtube" if source == "explore_youtube" else ""
        try:
            from ingestion.trends.trends_client_adapter import fetch_explore_related_queries
            rows = fetch_explore_related_queries(geo=geo, gprop=gprop, limit=limit)
            if rows:
                used_method = "pytrends"
        except Exception as e:
            last_error = str(e)
            logger.warning(f"[factory] pytrends failed for {source}: {e}")

        # 2. Selenium fallback
        if not rows and allow_selenium:
            try:
                from ingestion.trends.selenium_google_trends_provider import SeleniumGoogleTrendsProvider
                from app.config import load_config
                cfg = load_config("configs/base.yaml", "configs/local.yaml")
                cfg.selenium.enabled = True
                prov = SeleniumGoogleTrendsProvider(cfg)
                rows = prov.fetch_raw_trends(limit=limit, source=source)
                if rows:
                    used_method = "selenium"
            except Exception as e:
                last_error = str(e)
                logger.warning(f"[factory] Selenium fallback failed for {source}: {e}")

    else:
        last_error = f"Unknown source: {source!r}"
        logger.error(f"[factory] {last_error}")

    # 3. Manual CSV fallback (any source)
    if not rows and allow_manual:
        try:
            from ingestion.trends.manual_csv_loader import load_manual_csv
            rows = load_manual_csv(geo=geo, source_label=f"manual_{source}")
            if rows:
                used_method = "manual"
        except Exception as e:
            last_error = str(e)
            logger.warning(f"[factory] Manual CSV failed: {e}")

    actual_source = rows[0]["source"] if rows else source
    return {
        "rows":   rows,
        "source": actual_source,
        "method": used_method,
        "count":  len(rows),
        "error":  last_error if not rows else None,
    }

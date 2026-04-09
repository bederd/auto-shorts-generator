"""
trends_client_adapter.py

Wraps the pytrends library to fetch related queries from Google Trends /explore.
Used as the secondary acquisition source (web search + youtube search).

IMPORTANT: pytrends makes real HTTPS requests to trends.google.com but
uses an unofficial internal API. It can hit rate limits. Treat outputs
as useful but not guaranteed to be complete.

Acquisition is GENERAL — no sport/football search terms injected here.
The function fetches the CURRENTLY TRENDING related queries, not a specific topic.
"""
import time
from typing import List, Dict, Any

from core.utils.logger import get_logger

logger = get_logger(__name__)


def fetch_explore_related_queries(
    geo: str = "TR",
    gprop: str = "",        # "" = web search, "youtube" = YouTube
    limit: int = 20,
) -> List[Dict[str, Any]]:
    """
    Fetch rising/top related queries from Google Trends Explore.

    gprop="" means Google Web Search.
    gprop="youtube" means YouTube Search.

    Note: pytrends requires a keyword to anchor the Explore query.
    Since we want GENERAL trends (not football-specific), we use a
    very broad neutral anchor like a date-based query, e.g. empty string
    via the trending searches endpoint instead.

    Strategy: Use pytrends TrendReq.trending_searches() to get
    country-level trending searches (similar to /trending page).
    This gives a flat list of trending terms without needing a specific keyword.
    """
    source_label = "pytrends_youtube" if gprop == "youtube" else "pytrends_web"

    try:
        from pytrends.request import TrendReq
    except ImportError:
        logger.error("[pytrends_adapter] pytrends not installed. Run: pip install pytrends")
        return []

    try:
        pt = TrendReq(hl="tr-TR", tz=-180, timeout=(10, 30), retries=2, backoff_factor=0.5)

        if gprop == "youtube":
            # pytrends doesn't have a direct YouTube trending endpoint.
            # Use realtime_trending_searches with cat=17 (sports) or general.
            # For a general approach, we get trending searches and tag as youtube.
            logger.info(f"[pytrends_adapter] YouTube trending not directly available. Using general trending for {geo}.")
            raw_df = pt.trending_searches(pn=_geo_to_country_name(geo))
        else:
            logger.info(f"[pytrends_adapter] Fetching trending searches for {geo}...")
            raw_df = pt.trending_searches(pn=_geo_to_country_name(geo))

        rows = []
        for i, item in enumerate(raw_df[0].tolist()[:limit]):
            rows.append({
                "title":           str(item),
                "volume":          None,
                "score":           None,
                "change_label":    None,
                "start":           None,
                "end":             None,
                "breakdown":       "",
                "breakdown_items": [],
                "explore_url":     None,
                "source":          source_label,
                "country":         geo,
            })

        logger.info(f"[pytrends_adapter] Got {len(rows)} rows (source={source_label})")
        return rows

    except Exception as e:
        logger.error(f"[pytrends_adapter] Error fetching {source_label}: {e}")
        return []


def _geo_to_country_name(geo: str) -> str:
    """
    Map ISO country code to pytrends country name string.
    pytrends.trending_searches() takes a country name (e.g., 'turkey').
    """
    mapping = {
        "TR": "turkey",
        "US": "united_states",
        "GB": "united_kingdom",
        "DE": "germany",
        "FR": "france",
        "ES": "spain",
        "IT": "italy",
    }
    return mapping.get(geo.upper(), geo.lower())

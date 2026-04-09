from typing import Dict, Any, List
from core.models.trend_item import TrendItem
from core.utils.logger import get_logger
import hashlib

logger = get_logger(__name__)

class TrendNormalizer:
    """Converts raw scraping dictionaries into structured TrendItem models."""
    
    @staticmethod
    def map_to_model(raw_row: Dict[str, Any], context_id: str, prefix_id: str = "gt") -> TrendItem:
        """
        Safely extracts required fields from an unstructured dictionary.
        context_id (e.g. run_id) guarantees identical hashes for identical
        runs even across midnight boundaries.
        """
        title = raw_row.get("title")
        if not title:
            raise ValueError("Trend raw row is missing a 'title' attribute.")
            
        # Build deterministic ID based on title and static context_id
        hash_id = hashlib.md5(f"{title}_{context_id}".encode('utf-8')).hexdigest()[:8]
        trend_id = f"{prefix_id}_{hash_id}"
        
        return TrendItem(
            trend_id=trend_id,
            source=raw_row.get("source", "google_trends"),
            platform="google_search",
            title=title,
            volume_label=raw_row.get("volume", None),
            country=raw_row.get("country", "US"),
            raw_context=raw_row
        )

    @staticmethod
    def normalize_list(raw_rows: List[Dict[str, Any]], context_id: str) -> List[TrendItem]:
        normalized = []
        seen_ids = set()
        
        for row in raw_rows:
            try:
                item = TrendNormalizer.map_to_model(row, context_id)
                if item.trend_id not in seen_ids:
                    seen_ids.add(item.trend_id)
                    normalized.append(item)
            except Exception as e:
                logger.warning(f"Skipping malformed raw row due to error: {e}")
                
        return normalized

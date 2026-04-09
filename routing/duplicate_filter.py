from typing import List, Set
from core.models.trend_item import TrendItem
from core.utils.logger import get_logger
import re

logger = get_logger(__name__)

class DuplicateFilter:
    """Filters duplicate trends using heuristic string matching."""
    
    @staticmethod
    def _generate_fingerprint(title: str) -> str:
        """Creates a lightweight semantic fingerprint to catch similar titles."""
        # Lowercase and remove all non-alphanumeric characters
        clean = re.sub(r'[^a-z0-9]', '', title.lower())
        return clean
        
    @staticmethod
    def filter_trends(trends: List[TrendItem]) -> List[TrendItem]:
        """Removes trends with identical or extremely similar fingerprints."""
        logger.info("Filtering duplicate trends...")
        unique_trends = []
        seen_fingerprints: Set[str] = set()
        
        for trend in trends:
            fingerprint = DuplicateFilter._generate_fingerprint(trend.title)
            
            if fingerprint not in seen_fingerprints:
                seen_fingerprints.add(fingerprint)
                unique_trends.append(trend)
            else:
                logger.debug(f"Filtered duplicate/similar trend: {trend.title}")
                
        logger.info(f"Filtered {len(trends) - len(unique_trends)} duplicates.")
        return unique_trends

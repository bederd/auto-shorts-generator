from typing import List
from core.models.trend_item import TrendItem
from core.utils.logger import get_logger

logger = get_logger(__name__)

class SelectionPolicy:
    """Defines which ranked trends move forward into the research pipeline."""
    
    @staticmethod
    def select(ranked_trends: List[TrendItem], max_selected: int, min_score: float = 0.5) -> List[TrendItem]:
        """Filters out weak trends and limits output volume."""
        logger.info(f"Applying selection policy (max={max_selected}, min_score={min_score})...")
        
        valid_trends = [t for t in ranked_trends if t.routing_score >= min_score]
        
        if len(valid_trends) < len(ranked_trends):
            logger.info(f"Discarded {len(ranked_trends) - len(valid_trends)} trends below minimum score.")
            
        selected = valid_trends[:max_selected]
        logger.info(f"Selected strictly the top {len(selected)} trends for downstream research.")
        return selected

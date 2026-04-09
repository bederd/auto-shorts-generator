from typing import List
from core.models.trend_item import TrendItem
from core.utils.logger import get_logger

logger = get_logger(__name__)

class TrendRanker:
    """Scores TrendItems based on heuristics for downstream prioritization."""
    
    CATEGORY_WEIGHTS = {
        "tech": 1.5,
        "news": 1.2,
        "viral": 1.3,
        "sports": 0.8,
        "shopping": 0.5,
        "unknown": 0.2
    }

    @staticmethod
    def rank(trends: List[TrendItem]) -> List[TrendItem]:
        logger.info(f"Ranking {len(trends)} trends...")
        
        for trend in trends:
            score = 1.0
            
            # 1. Category Weighting
            score *= TrendRanker.CATEGORY_WEIGHTS.get(trend.category, 0.5)
            
            # 2. Volume Label Parsing (e.g., '100K+' -> stronger signal)
            if trend.volume_label:
                if "M+" in trend.volume_label:
                    score *= 2.0
                elif "K+" in trend.volume_label:
                    try:
                        val = int(trend.volume_label.replace("K+", "").strip())
                        if val > 500:
                            score *= 1.5
                        elif val > 100:
                            score *= 1.2
                    except ValueError:
                        pass
                        
            # 3. Title Clarity Penalty
            if len(trend.title) < 5:
                score *= 0.5  # Too short
                
            trend.routing_score = round(score, 2)
            
        ranked = sorted(trends, key=lambda x: x.routing_score, reverse=True)
        return ranked

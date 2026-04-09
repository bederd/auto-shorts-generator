from typing import List
from core.models.trend_item import TrendItem
from core.utils.logger import get_logger

logger = get_logger(__name__)

class RouterAgent:
    """
    Classifies TrendItems into actionable categories.
    Designed to fallback on deterministic rules, with future support for LLM pipelines.
    """
    
    CATEGORIES = ["news", "sports", "viral", "shopping", "tech", "unknown"]
    
    def __init__(self, use_llm: bool = False):
        self.use_llm = use_llm
        
    def classify(self, trends: List[TrendItem]) -> List[TrendItem]:
        logger.info(f"Classifying {len(trends)} trends...")
        classified = []
        for trend in trends:
            if self.use_llm:
                trend.category = self._llm_classify(trend)
            else:
                trend.category = self._deterministic_classify(trend)
            classified.append(trend)
        return classified
        
    def _deterministic_classify(self, trend: TrendItem) -> str:
        """Rule-based heuristic classifier."""
        title = trend.title.lower()
        if any(w in title for w in ["game", "score", "nba", "nfl", "soccer", "football", "league"]):
            return "sports"
        if any(w in title for w in ["ai", "tech", "apple", "google", "software", "update"]):
            return "tech"
        if any(w in title for w in ["deal", "sale", "buy", "discount", "black friday"]):
            return "shopping"
        if any(w in title for w in ["police", "court", "election", "president", "breaking"]):
            return "news"
        if any(w in title for w in ["viral", "tiktok", "celebrity", "drama"]):
            return "viral"
            
        return "unknown"
        
    def _llm_classify(self, trend: TrendItem) -> str:
        """Placeholder for future Vibeship Spawner prompt injection."""
        logger.debug("LLM classification requested but not implemented. Falling back to deterministic.")
        return self._deterministic_classify(trend)

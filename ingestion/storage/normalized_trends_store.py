import os
import json
from typing import List
from core.models.trend_item import TrendItem
from core.utils.logger import get_logger
from app.config import StorageConfig

logger = get_logger(__name__)

class NormalizedTrendsStore:
    """Persists validated Pydantic TrendItem models to disk."""
    
    def __init__(self, config: StorageConfig):
        self.processed_dir = config.processed_dir
        os.makedirs(self.processed_dir, exist_ok=True)
        
    def save(self, trends: List[TrendItem], run_id: str) -> str:
        if not trends:
            return ""
            
        filename = f"normalized_trends_{run_id}.json"
        run_dir = os.path.join(self.processed_dir, run_id)
        os.makedirs(run_dir, exist_ok=True)
        
        filepath = os.path.join(run_dir, filename)
        
        data = [t.model_dump(mode="json") for t in trends]
        
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"[{run_id}] Saved {len(trends)} normalized items to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"[{run_id}] Failed to save normalized trends artifact: {e}")
            raise

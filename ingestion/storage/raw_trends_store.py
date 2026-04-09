import os
import json
from typing import Dict, Any, List
from core.utils.logger import get_logger
from app.config import StorageConfig

logger = get_logger(__name__)

class RawTrendsStore:
    """Persists raw dictionaries to disk before normalizer passes."""
    
    def __init__(self, config: StorageConfig):
        self.raw_dir = config.raw_dir
        os.makedirs(self.raw_dir, exist_ok=True)
        
    def save(self, raw_rows: List[Dict[str, Any]], run_id: str, prefix: str = "raw_trends") -> str:
        if not raw_rows:
            return ""
            
        filename = f"{prefix}_{run_id}.json"
        run_dir = os.path.join(self.raw_dir, run_id)
        os.makedirs(run_dir, exist_ok=True)
        
        filepath = os.path.join(run_dir, filename)
        
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(raw_rows, f, indent=2, ensure_ascii=False)
            logger.info(f"[{run_id}] Saved {len(raw_rows)} raw rows to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"[{run_id}] Failed to save raw trends artifact: {e}")
            raise

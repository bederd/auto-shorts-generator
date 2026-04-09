import os
import json
from typing import List
from core.models.sports_match_packet import SportsMatchPacket
from core.utils.logger import get_logger
from app.config import StorageConfig

logger = get_logger(__name__)

class SportsMatchPacketsStore:
    def __init__(self, config: StorageConfig):
        self.packets_dir = os.path.join(config.processed_dir, "sports_packets")
        os.makedirs(self.packets_dir, exist_ok=True)
        
    def save(self, packets: List[SportsMatchPacket], run_id: str) -> str:
        if not packets:
            return ""
            
        filename = f"sports_packets_{run_id}.json"
        run_dir = os.path.join(self.packets_dir, run_id)
        os.makedirs(run_dir, exist_ok=True)
        
        filepath = os.path.join(run_dir, filename)
        data = [p.model_dump(mode="json") for p in packets]
        
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"[{run_id}] Saved {len(packets)} sports match packets to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"[{run_id}] Failed to save sports match packets: {e}")
            raise

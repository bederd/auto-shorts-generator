import os
import json
from typing import List
from core.models.video_function_package import VideoFunctionPackage
from core.utils.logger import get_logger
from app.config import StorageConfig

logger = get_logger(__name__)

class VideoFunctionPackagesStore:
    def __init__(self, config: StorageConfig):
        self.packages_dir = os.path.join(config.processed_dir, "video_function_packages")
        os.makedirs(self.packages_dir, exist_ok=True)
        
    def save(self, packages: List[VideoFunctionPackage], run_id: str) -> str:
        if not packages: return ""
        filename = f"ai_models_match_prediction_v1_{run_id}.json"
        run_dir = os.path.join(self.packages_dir, run_id)
        os.makedirs(run_dir, exist_ok=True)
        filepath = os.path.join(run_dir, filename)
        
        data = [p.model_dump(mode="json") for p in packages]
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"[{run_id}] Saved {len(packages)} Video Function Packages to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"[{run_id}] Failed to save video packages: {e}")
            raise

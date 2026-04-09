from pydantic import BaseModel, Field
from typing import Dict, Any, List
from core.models.ai_model_prediction_packet import AIModelPredictionPacket
from datetime import datetime
from core.utils.time_utils import now_utc

class VideoFunctionPackage(BaseModel):
    package_id: str
    run_id: str
    source_packet_id: str
    function_name: str
    sport_type: str
    language: str
    market: str
    title_context: Dict[str, str] = Field(default_factory=dict)
    intro_hook: str
    ai_predictions: List[AIModelPredictionPacket] = Field(default_factory=list)
    outro_cta: str
    script_segments: List[Dict[str, Any]] = Field(default_factory=list)
    overlay_plan: Dict[str, Any] = Field(default_factory=dict)
    motion_blueprint: Dict[str, Any] = Field(default_factory=dict)
    asset_plan: Dict[str, Any] = Field(default_factory=dict)
    tts_plan: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=now_utc)

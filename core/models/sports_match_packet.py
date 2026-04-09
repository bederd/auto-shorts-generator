from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from core.utils.time_utils import now_utc

class SportsMatchPacket(BaseModel):
    packet_id: str
    run_id: str
    trend_id: str
    source_title: str
    category: str = "sports"
    sport_type: str = "unknown"
    detection_type: str = "ambiguous_sports_event"
    team_a: Optional[str] = None
    team_b: Optional[str] = None
    match_state: str = "unknown"
    confidence: float = 0.0
    parse_confidence: float = 0.0
    packet_quality: str = "low"
    extracted_context: Dict[str, Any] = Field(default_factory=dict)
    analysis: Dict[str, Any] = Field(default_factory=dict)
    prediction: Dict[str, Any] = Field(default_factory=dict)
    hooks: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=now_utc)

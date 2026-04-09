from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
from core.utils.time_utils import now_utc

class TrendItem(BaseModel):
    """Normalized representation of a single trending topic."""
    trend_id: str
    source: str
    platform: str
    title: str
    volume_label: Optional[str] = None
    country: str
    captured_at: datetime = Field(default_factory=now_utc)
    raw_context: Dict[str, Any] = Field(default_factory=dict)
    
    # Routing specific fields
    category: str = "unclassified"
    routing_score: float = 0.0

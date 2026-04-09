from pydantic import BaseModel, Field
from typing import Dict, Any, List

class ContentPacket(BaseModel):
    """The structured narrative ready to be mapped to a render template."""
    content_id: str
    trend_id: str
    language: str
    category: str
    angle: str
    priority_score: float
    verification: Dict[str, Any] = Field(default_factory=dict)
    story: Dict[str, Any] = Field(default_factory=dict)
    visual_plan: Dict[str, Any] = Field(default_factory=dict)
    audio_plan: Dict[str, Any] = Field(default_factory=dict)
    template_candidates: List[str] = Field(default_factory=list)

from pydantic import BaseModel
from typing import Optional

class AIModelPredictionPacket(BaseModel):
    label: str
    persona_type: str
    winner_guess: str
    score_guess: str
    rationale_line: str
    confidence_label: str
    scenario_type: str
    visual_hint: Optional[str] = None

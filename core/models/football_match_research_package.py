from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class FootballMatchResearchPackage(BaseModel):
    """
    The outcome of the match research stage. Ready to be used for video generation.
    """
    package_id: str
    run_id: str
    unified_match_id: str
    
    # Basic Info
    canonical_match_title: str
    team_a: str
    team_b: str
    sport_type: str = "football"
    match_state: str  # upcoming, live, finished
    
    # Localization
    language: str  # 'tr' or 'en'
    language_reason: str
    
    # Research Data
    competition_hint: Optional[str] = None
    previous_match_hint: Optional[str] = None
    rivalry_hint: Optional[str] = None
    story_angle_candidates: List[str] = Field(default_factory=list)
    research_notes: str = ""
    evidence_snippets: List[str] = Field(default_factory=list)
    
    # Source Info
    sources_seen: List[str] = Field(default_factory=list)
    source_signals: Dict[str, Any] = Field(default_factory=dict)
    
    # Pipeline Metadata
    ready_for_video_functions: bool = False
    suggested_function: Optional[str] = None  # e.g. 'ai_models_match_prediction_v1'
    
    metadata: Dict[str, Any] = Field(default_factory=dict)

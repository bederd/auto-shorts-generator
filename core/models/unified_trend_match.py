from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class UnifiedTrendMatch(BaseModel):
    """
    A deduplicated football match found across one or more trend sources.
    """
    match_id: str = Field(..., description="Unique ID for this match (e.g. md5 of sorted normalized teams)")
    canonical_title: str = Field(..., description="The cleanest title found among sources")
    team_a: str
    team_b: str
    
    # Provenance
    sources_seen: List[str] = Field(default_factory=list, description="List of source keys: 'trending', 'web_search', 'youtube_search'")
    source_entries: List[Dict[str, Any]] = Field(default_factory=list, description="Original TrendItem data from each source")
    
    # Aggregated signals
    max_confidence: float = 0.0
    total_volume_score: float = 0.0
    combined_breakdown: List[str] = Field(default_factory=list)
    
    metadata: Dict[str, Any] = Field(default_factory=dict)

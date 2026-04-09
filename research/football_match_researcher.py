import hashlib
from typing import List, Optional
from core.models.unified_trend_match import UnifiedTrendMatch
from core.models.football_match_research_package import FootballMatchResearchPackage
from sports.match_state import MatchState
from sports.language_selector import LanguageSelector
from core.utils.logger import get_logger

logger = get_logger(__name__)

class FootballMatchResearcher:
    """
    Performs 'research' on a unified match item to produce a rich research package.
    In the current MVP, this research is context-driven (using trend signals) 
    rather than live-web search.
    """
    
    @staticmethod
    def research(match: UnifiedTrendMatch, run_id: str) -> FootballMatchResearchPackage:
        match_title = match.canonical_title
        combined_bd = " ".join(match.combined_breakdown)
        
        # 1. State
        state = MatchState.infer(match_title, breakdown=combined_bd)
        # Heuristic for matches: if unknown but appearing in top trends, assume upcoming or live
        if state == "unknown":
            state = "upcoming"
            
        # 2. Language
        lang, lang_reason = LanguageSelector.select(match)
        
        # 3. Competition Hint
        comp = None
        if "champions league" in combined_bd.lower(): comp = "Champions League"
        elif "premier league" in combined_bd.lower(): comp = "Premier League"
        elif "super lig" in combined_bd.lower() or "süper lig" in combined_bd.lower(): comp = "Süper Lig"
        elif "la liga" in combined_bd.lower(): comp = "La Liga"
        
        # 4. Story Angles
        angles = []
        if state == "upcoming":
            angles.append("pre_match_prediction")
            if "derbi" in match_title.lower() or "derby" in match_title.lower():
                angles.append("rivalry_clash")
        elif state == "finished":
            angles.append("post_match_analysis")
            
        # 5. Asset/Function readiness
        ready = (state == "upcoming")
        suggested = "ai_models_match_prediction_v1" if ready else None
        
        package = FootballMatchResearchPackage(
            package_id=f"res_{hashlib.md5((match.match_id + run_id).encode()).hexdigest()[:8]}",
            run_id=run_id,
            unified_match_id=match.match_id,
            canonical_match_title=match_title,
            team_a=match.team_a,
            team_b=match.team_b,
            match_state=state,
            language=lang,
            language_reason=lang_reason,
            competition_hint=comp,
            story_angle_candidates=angles,
            sources_seen=match.sources_seen,
            ready_for_video_functions=ready,
            suggested_function=suggested,
            research_notes=f"Unified from {len(match.sources_seen)} sources."
        )
        
        return package

import hashlib
from typing import List, Dict, Optional
from core.models.trend_item import TrendItem
from core.models.unified_trend_match import UnifiedTrendMatch
from sports.match_parser import MatchParser
from core.utils.logger import get_logger

logger = get_logger(__name__)

class TrendMerge:
    """
    Handles deduplication of football matches across multiple sources.
    Matches are merged if they share the same normalized team pair.
    """
    
    @staticmethod
    def merge_to_matches(trend_items: List[TrendItem]) -> List[UnifiedTrendMatch]:
        """
        Takes a list of TrendItems (likely from different sources) and
        returns a list of deduplicated UnifiedTrendMatch objects.
        
        Only items detected as 'full_match' are considered for merging.
        """
        # Intermediate store: key is sorted tuple of (team_a, team_b)
        temp_store: Dict[tuple, UnifiedTrendMatch] = {}
        
        for item in trend_items:
            # We assume sports detection was already run or we run it here
            # For simplicity, we use the parser directly if detection was full_match
            # In a real pipeline, detection_type is part of the TrendItem or passed along.
            
            # Since TrendItem doesn't carry detection_type yet (it's in the packet), 
            # we'll use a simplified check here or assume items passed are candidates.
            from sports.match_detector import MatchDetector
            det = MatchDetector.detect(item)
            
            if det["detection_type"] != "full_match":
                continue
                
            p_res = MatchParser.parse_teams(item.title, det["detection_type"])
            if not p_res["team_a"] or not p_res["team_b"]:
                continue
                
            t_a = p_res["team_a"].lower().strip()
            t_b = p_res["team_b"].lower().strip()
            # Canonical key: sorted teams
            match_key = tuple(sorted([t_a, t_b]))
            
            # Source key
            source = item.source or "unknown"
            
            if match_key not in temp_store:
                match_id = f"match_{hashlib.md5(':'.join(match_key).encode()).hexdigest()[:8]}"
                temp_store[match_key] = UnifiedTrendMatch(
                    match_id=match_id,
                    canonical_title=item.title,
                    team_a=p_res["team_a"],
                    team_b=p_res["team_b"],
                    sources_seen=[source],
                    source_entries=[item.model_dump()],
                    max_confidence=det["confidence"],
                    combined_breakdown=item.raw_context.get("breakdown_items", [])
                )
            else:
                match = temp_store[match_key]
                if source not in match.sources_seen:
                    match.sources_seen.append(source)
                match.source_entries.append(item.model_dump())
                match.max_confidence = max(match.max_confidence, det["confidence"])
                
                # Merge breakdown
                new_bd = item.raw_context.get("breakdown_items", [])
                for b in new_bd:
                    if b not in match.combined_breakdown:
                        match.combined_breakdown.append(b)
                        
                # Keep the 'shorter' or 'cleaner' title as canonical if possible?
                # For now, just keep the first one found or longest.
                if len(item.title) < len(match.canonical_title):
                     match.canonical_title = item.title

        return list(temp_store.values())

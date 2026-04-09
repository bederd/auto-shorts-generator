from typing import Tuple
from core.models.unified_trend_match import UnifiedTrendMatch
from sports.sport_type_inferer import SportTypeInferer

class LanguageSelector:
    """
    Decides between Turkish and English output for a match research package.
    """
    
    @staticmethod
    def select(match: UnifiedTrendMatch) -> Tuple[str, str]:
        """
        Returns (language_code, reason).
        
        Logic:
        - If any team is a major Turkish club -> Turkish
        - If the trend source is highly Turkish-oriented -> Turkish
        - If it's a major European match without Turkish involvement -> English
        """
        title = match.canonical_title.lower()
        combined = title + " " + " ".join(match.combined_breakdown).lower()
        
        # Check against Turkish football clubs (already in SportTypeInferer)
        from sports.sport_type_inferer import SportTypeInferer
        is_tr_team = any(club in title for club in SportTypeInferer._FOOTBALL_TURKISH_CLUBS)
        
        if is_tr_team:
            return "tr", "Turkish club involvement detected in match title."
            
        # Check breakdown for Turkish signals
        tr_signals = ["maçı", "özet", "izle", "haberleri", "saat kaçta", "hangi kanalda"]
        if any(s in combined for s in tr_signals):
            return "tr", "Turkish language search signals detected in trend context."
            
        # Default for European matches in this global era
        return "en", "Major European match with no specific Turkish involvement signals; defaulting to English for global reach."

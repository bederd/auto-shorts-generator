from core.models.trend_item import TrendItem
import re
from typing import Dict, Any

class MatchDetector:
    # ' - ' (space-surrounded) is the dominant separator in Google Trends titles
    # for match titles: 'bournemouth - manchester united', 'cagliari - napoli'
    # \b-\b would only match word-word hyphenation, not ' - ' spacing.
    STRONG_MATCH_SEP = [
        r"\bvs\.?\b",           # "vs" or "vs."
        r" - ",                  # standard GT match format: 'team_a - team_b'
        r"\bversus\b",
    ]
    MATCH_NOUNS = [r"\bmaçı\b", r"\bözeti\b", r"\bcanlı\b", r"\bscore\b", r"\bderbi\b", r"\bfinals\b"]
    NEWS_NOUNS  = [r"\btransfer\b", r"\bhaber\b", r"\bbaşkan\b", r"\bistifa\b", r"\bsakatlık\b", r"\bkadro\b"]
    
    @staticmethod
    def detect(trend: TrendItem) -> Dict[str, Any]:
        res = {
            "is_match_like": False,
            "detection_type": "not_match",
            "confidence": 0.0,
            "reasons": []
        }
        
        # Allow 'sports' or 'unclassified' items through the detector.
        # Items labeled 'unclassified' haven't been routed yet but may still
        # be sports trends. The category guard only hard-rejects explicit
        # non-sports categories (e.g. 'entertainment', 'business').
        REJECTED_CATEGORIES = {"entertainment", "technology", "business", "politics", "health"}
        if trend.category in REJECTED_CATEGORIES:
            res["reasons"].append(f"Category {trend.category!r} excluded from match detection.")
            return res
            
        t_low = trend.title.lower()
        
        if any(re.search(n, t_low) for n in MatchDetector.NEWS_NOUNS):
            res["reasons"].append("Contains structural news/transfer nouns.")
            res["detection_type"] = "single_team_event" if any(x in t_low for x in ["galatasaray", "fenerbahçe", "beşiktaş"]) else "not_match"
            res["confidence"] = 0.2
            return res
            
        has_strong = any(re.search(s, t_low) for s in MatchDetector.STRONG_MATCH_SEP)
        has_nouns = sum(1 for n in MatchDetector.MATCH_NOUNS if re.search(n, t_low))
        
        if has_strong:
            res["is_match_like"] = True
            res["detection_type"] = "full_match"
            res["confidence"] = min(1.0, 0.7 + (has_nouns * 0.15))
            res["reasons"].append("Strong vs/- separator detected.")
            return res
            
        if has_nouns > 0:
            res["is_match_like"] = True
            res["detection_type"] = "full_match" if has_nouns >= 2 else "ambiguous_sports_event"
            res["confidence"] = min(1.0, 0.4 + (has_nouns * 0.2))
            res["reasons"].append(f"Found {has_nouns} weak match modifier nouns.")
            return res
            
        res["detection_type"] = "single_team_event"
        res["is_match_like"] = False
        res["confidence"] = 0.3
        res["reasons"].append("Sports context but lacks internal match separators.")
        return res

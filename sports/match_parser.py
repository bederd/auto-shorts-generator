import re
from typing import Dict, Any

class MatchParser:
    EVENT_MODIFIERS = [r'(?i)\bmaçı\b', r'(?i)\bözeti\b', r'(?i)\bözet\b', r'(?i)\bcanlı\b', 
                       r'(?i)\bizle\b', r'(?i)\bscore\b', r'(?i)\bhighlights\b', r'(?i)\bfinals\b']
                       
    @staticmethod
    def parse_teams(title: str, detection_type: str) -> Dict[str, Any]:
        out = {"team_a": None, "team_b": None, "parse_confidence": 0.0, "event_modifiers": [], "residual_tokens": ""}
        clean = title
        
        for mod in MatchParser.EVENT_MODIFIERS:
            matched = re.findall(mod, clean)
            if matched:
                out["event_modifiers"].extend([m.lower() for m in matched])
                clean = re.sub(mod, "", clean).strip()
        
        out["residual_tokens"] = clean
        
        if detection_type == "full_match":
            for splitter in ["-", r'(?i)\bvs\b']:
                parts = re.split(splitter, clean) if "vs" in splitter else clean.split(splitter)
                if len(parts) >= 2 and parts[0].strip() and parts[1].strip():
                    out["team_a"] = parts[0].strip()
                    out["team_b"] = parts[1].strip()
                    out["parse_confidence"] = 0.9
                    return out
            
            words = clean.split()
            if len(words) == 2:
                out["team_a"] = words[0].strip()
                out["team_b"] = words[1].strip()
                out["parse_confidence"] = 0.6
                return out
                
            out["parse_confidence"] = 0.2
            out["team_a"] = clean 
            
        elif detection_type in ["single_team_event", "ambiguous_sports_event"]:
            out["team_a"] = clean
            out["parse_confidence"] = 0.8
            
        return out

from typing import Dict, Any, Optional

class SimplePredictor:
    @staticmethod
    def predict(team_a: Optional[str], team_b: Optional[str], sport_type: str, detection_type: str) -> Dict[str, Any]:
        pred = {
            "winner_guess": "unknown",
            "score_guess": "unknown",
            "confidence": 0.1,
            "rationale": "Insufficient structured historical data.",
            "method": "heuristic_fallback",
            "prediction_scope": "unknown"
        }
        
        if detection_type != "full_match" or not team_a or not team_b:
            pred["prediction_scope"] = "partial" if team_a else "unknown"
            pred["rationale"] = "Not a full match context capable of score prediction."
            return pred
            
        pred["prediction_scope"] = "full_match"
        pred["winner_guess"] = f"{team_a} (Home/Listed first advantage heuristics)"
        pred["confidence"] = 0.25
        pred["method"] = "baseline_heuristic"
        
        if sport_type == "basketball":
            pred["score_guess"] = "110-105 or 105-100 Range"
            pred["rationale"] = "Generic high-scoring basketball heuristic applied."
        elif sport_type == "football":
            pred["score_guess"] = "2-1, 1-1, or 1-0"
            pred["rationale"] = "Generic low-scoring football heuristic applied."
        else:
            pred["score_guess"] = "Close Match"
            
        return pred

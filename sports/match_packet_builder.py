import hashlib
from typing import Optional
from core.models.trend_item import TrendItem
from core.models.sports_match_packet import SportsMatchPacket
from sports.match_detector import MatchDetector
from sports.match_parser import MatchParser
from sports.match_state import MatchState
from sports.simple_predictor import SimplePredictor
from sports.sport_type_inferer import SportTypeInferer
from sports.hooks_generator import HooksGenerator
from core.utils.logger import get_logger

logger = get_logger(__name__)

class MatchPacketBuilder:
    @staticmethod
    def build(trend: TrendItem, run_id: str) -> Optional[SportsMatchPacket]:
        det = MatchDetector.detect(trend)
        
        if det["detection_type"] == "not_match":
            return None
            
        p_res = MatchParser.parse_teams(trend.title, det["detection_type"])
        sport = SportTypeInferer.infer(trend.title)
        state = MatchState.infer(trend.title)
        prediction = SimplePredictor.predict(p_res["team_a"], p_res["team_b"], sport, det["detection_type"])
        hooks = HooksGenerator.generate(det["detection_type"], sport, p_res["team_a"], p_res["team_b"])
        
        quality = "low"
        if det["detection_type"] == "full_match" and p_res["parse_confidence"] > 0.5:
            quality = "high"
        elif det["detection_type"] == "single_team_event" and p_res["team_a"]:
            quality = "medium"
            
        packet_id = f"pkt_{hashlib.md5(trend.trend_id.encode('utf-8')).hexdigest()[:8]}"
        
        return SportsMatchPacket(
            packet_id=packet_id,
            run_id=run_id,
            trend_id=trend.trend_id,
            source_title=trend.title,
            category=trend.category,
            sport_type=sport,
            detection_type=det["detection_type"],
            team_a=p_res["team_a"],
            team_b=p_res["team_b"],
            match_state=state,
            confidence=det["confidence"],
            parse_confidence=p_res["parse_confidence"],
            packet_quality=quality,
            extracted_context={
                "reasons": det["reasons"],
                "event_modifiers": p_res["event_modifiers"],
                "residual_tokens": p_res["residual_tokens"]
            },
            analysis={"parsed": bool(p_res["team_a"])},
            prediction=prediction,
            hooks=hooks
        )

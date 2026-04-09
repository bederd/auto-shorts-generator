import pytest
from core.models.trend_item import TrendItem
from sports.match_detector import MatchDetector
from sports.match_parser import MatchParser
from sports.match_packet_builder import MatchPacketBuilder

def test_match_detector():
    t_match = TrendItem(trend_id="1", source="x", platform="y", title="Beşiktaş - Kasımpaşa", country="TR", category="sports")
    t_news = TrendItem(trend_id="2", source="x", platform="y", title="Galatasaray transfer haberleri", country="TR", category="sports")
    t_non_match = TrendItem(trend_id="3", source="x", platform="y", title="iPhone AI update", country="US", category="tech")
    
    det_m = MatchDetector.detect(t_match)
    assert det_m["detection_type"] == "full_match"
    assert "vs/-" in str(det_m["reasons"])
    
    det_n = MatchDetector.detect(t_news)
    assert det_n["detection_type"] == "single_team_event"
    
    det_no = MatchDetector.detect(t_non_match)
    assert det_no["detection_type"] == "not_match"

def test_match_parser():
    res = MatchParser.parse_teams("Galatasaray Fenerbahçe maçı", "full_match")
    assert res["team_a"] == "Galatasaray"
    assert res["team_b"] == "Fenerbahçe"
    assert "maçı" in res["event_modifiers"]
    
    res2 = MatchParser.parse_teams("NBA Finals Lakers vs Celtics", "full_match")
    assert res2["team_a"] == "NBA Lakers" or "Lakers" in res2["team_a"]
    
def test_match_packet_builder():
    t_match = TrendItem(trend_id="1", source="x", platform="y", title="Beşiktaş - Kasımpaşa", country="TR", category="sports")
    packet = MatchPacketBuilder.build(t_match, "run_id_xxx")
    assert packet.packet_quality == "high"
    assert packet.sport_type == "football"
    assert len(packet.hooks) > 0

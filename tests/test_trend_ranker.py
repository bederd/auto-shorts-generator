from core.models.trend_item import TrendItem
from routing.trend_ranker import TrendRanker

def test_trend_ranking_logic():
    t1 = TrendItem(trend_id="1", source="mock", platform="web", title="Tech AI System", country="US", category="tech", volume_label="2M+")
    t2 = TrendItem(trend_id="2", source="mock", platform="web", title="Unknown blob", country="US", category="unknown")
    
    ranked = TrendRanker.rank([t2, t1])
    
    assert ranked[0].trend_id == "1"
    assert ranked[0].routing_score > ranked[1].routing_score

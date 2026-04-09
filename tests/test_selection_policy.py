from core.models.trend_item import TrendItem
from routing.selection_policy import SelectionPolicy

def test_selection_policy():
    trends = [
        TrendItem(trend_id="1", source="mock", platform="web", title="A", country="US", routing_score=2.0),
        TrendItem(trend_id="2", source="mock", platform="web", title="B", country="US", routing_score=0.2), # Below 0.5 threshold
        TrendItem(trend_id="3", source="mock", platform="web", title="C", country="US", routing_score=1.5)
    ]
    
    selected = SelectionPolicy.select(trends, max_selected=1)
    
    assert len(selected) == 1
    assert selected[0].trend_id == "1"

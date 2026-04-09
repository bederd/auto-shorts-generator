from core.models.trend_item import TrendItem
from routing.duplicate_filter import DuplicateFilter

def test_duplicate_routing():
    trends = [
        TrendItem(trend_id="1", source="mock", platform="web", title="OpenAI ChatGPT", country="US"),
        TrendItem(trend_id="2", source="mock", platform="web", title="Open AI Chat GPT", country="US"),
        TrendItem(trend_id="3", source="mock", platform="web", title="SpaceX Launch", country="US")
    ]
    
    unique_trends = DuplicateFilter.filter_trends(trends)
    assert len(unique_trends) == 2

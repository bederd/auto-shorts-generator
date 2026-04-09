from core.models.trend_item import TrendItem
from routing.router_agent import RouterAgent

def test_deterministic_router():
    router = RouterAgent(use_llm=False)
    trends = [
        TrendItem(trend_id="1", source="mock", platform="web", title="NBA final score", country="US"),
        TrendItem(trend_id="2", source="mock", platform="web", title="Apple releases new AI update", country="US")
    ]
    
    classified = router.classify(trends)
    assert classified[0].category == "sports"
    assert classified[1].category == "tech"

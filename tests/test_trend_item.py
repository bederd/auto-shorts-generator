from core.models.trend_item import TrendItem
from datetime import datetime, timezone

def test_trend_item_creation():
    item = TrendItem(
        trend_id="t123",
        source="google_trends",
        platform="web",
        title="AI Automation",
        country="US"
    )
    assert item.trend_id == "t123"
    assert getattr(item, "volume_label", None) is None
    assert item.captured_at.tzinfo == timezone.utc

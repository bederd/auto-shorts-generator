import pytest
from ingestion.trends.normalizer import TrendNormalizer

def test_raw_to_trend_item():
    raw_row = {
        "title": "Quantum Computing 2026",
        "volume": "500K+",
        "source": "GoogleTrends",
        "country": "US",
        "random_meta": "xyz"
    }
    
    run_id = "test_run_123"
    item = TrendNormalizer.map_to_model(raw_row, run_id)
    
    assert item.title == "Quantum Computing 2026"
    assert item.volume_label == "500K+"
    assert item.country == "US"
    assert item.platform == "google_search"
    assert item.trend_id.startswith("gt_")
    assert item.raw_context == raw_row
    assert item.raw_context["random_meta"] == "xyz"

def test_missing_title_raises_error():
    raw_row = {"volume": "100K"}
    with pytest.raises(ValueError, match="missing a 'title'"):
        TrendNormalizer.map_to_model(raw_row, "run_id")

def test_duplicate_handling_and_determinism():
    raw_rows = [
        {"title": "OpenAI"},
        {"title": "OpenAI"},
        {"title": "SpaceX"}
    ]
    
    items = TrendNormalizer.normalize_list(raw_rows, "stable_run_1")
    assert len(items) == 2
    
    # Prove determinism regardless of external time
    items_again = TrendNormalizer.normalize_list(raw_rows, "stable_run_1")
    assert items[0].trend_id == items_again[0].trend_id
    
    items_diff_run = TrendNormalizer.normalize_list(raw_rows, "stable_run_2")
    assert items[0].trend_id != items_diff_run[0].trend_id

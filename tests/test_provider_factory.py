import pytest
from app.config import MasterConfig, PipelineConfig
from ingestion.trends.provider_factory import get_trend_provider
from ingestion.trends.selenium_google_trends_provider import SeleniumGoogleTrendsProvider

def test_selenium_provider_selected():
    config = MasterConfig(pipeline=PipelineConfig(trend_provider="selenium"))
    provider = get_trend_provider(config)
    assert isinstance(provider, SeleniumGoogleTrendsProvider)

def test_unsupported_provider():
    config = MasterConfig(pipeline=PipelineConfig(trend_provider="random_abc_123"))
    with pytest.raises(ValueError, match="Unsupported trend provider"):
        get_trend_provider(config)

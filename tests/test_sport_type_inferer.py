"""
tests/test_sport_type_inferer.py
Deterministic unit tests for the corrected SportTypeInferer.
All test cases come from real Google Trends TR live data (2026-03-20).
"""
import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sports.sport_type_inferer import SportTypeInferer


class TestSportTypeInferer:
    # ── Live data: the critical misclassification case ────────────────────────

    def test_fenerbahce_olimpia_milano_is_basketball(self):
        """fenerbahçe - olimpia milano is a EuroLeague basketball match."""
        result = SportTypeInferer.infer(
            "fenerbahçe - olimpia milano",
            breakdown="fenerbahçe beko;fb beko;euroleague"
        )
        assert result == "basketball", (
            "fenerbahçe + euroleague breakdown MUST be basketball, not football"
        )

    def test_fenerbahce_olimpia_milano_title_only_is_basketball(self):
        """'olimpia milano' alone is a definitive basketball signal."""
        result = SportTypeInferer.infer("fenerbahçe - olimpia milano")
        assert result == "basketball"

    # ── Live data: real European football matches ─────────────────────────────

    def test_bournemouth_manchester_united_is_football(self):
        result = SportTypeInferer.infer("bournemouth - manchester united")
        assert result == "football"

    def test_cagliari_napoli_is_football(self):
        result = SportTypeInferer.infer("cagliari - napoli")
        assert result == "football"

    def test_villarreal_real_sociedad_is_football(self):
        result = SportTypeInferer.infer("villarreal - real sociedad")
        assert result == "football"

    def test_rb_leipzig_hoffenheim_is_football(self):
        result = SportTypeInferer.infer("rb leipzig - hoffenheim")
        assert result == "football"

    def test_genoa_udinese_is_football(self):
        result = SportTypeInferer.infer("genoa - udinese")
        assert result == "football"

    def test_rayo_vallecano_samsunspor_is_football(self):
        result = SportTypeInferer.infer("rayo vallecano - samsunspor")
        assert result == "football"

    # ── Turkish football clubs ─────────────────────────────────────────────────

    def test_galatasaray_is_football(self):
        result = SportTypeInferer.infer("Galatasaray - Fenerbahçe")
        assert result == "football"

    def test_samsunspor_is_football(self):
        result = SportTypeInferer.infer("Samsunspor maçı")
        assert result == "football"

    # ── Basketball keywords ───────────────────────────────────────────────────

    def test_nba_is_basketball(self):
        result = SportTypeInferer.infer("lakers - celtics nba")
        assert result == "basketball"

    def test_euroleague_keyword_is_basketball(self):
        result = SportTypeInferer.infer("Anadolu Efes - CSKA", breakdown="euroleague")
        assert result == "basketball"

    def test_beko_brand_is_basketball(self):
        """Fenerbahçe Beko is the basketball club, not football."""
        result = SportTypeInferer.infer("Fenerbahçe Beko maçı")
        assert result == "basketball"

    # ── Non-sports trends should not be football ──────────────────────────────

    def test_non_sport_title_is_unknown(self):
        result = SportTypeInferer.infer("kurban bayramı 2026", breakdown="kurban bayramı")
        assert result == "unknown"

    def test_music_star_is_unknown(self):
        result = SportTypeInferer.infer("aleyna kalaycıoğlu", breakdown="canbay;müzik")
        assert result == "unknown"


class TestMatchState:
    from sports.match_state import MatchState

    def test_upcoming_from_breakdown_bahis(self):
        from sports.match_state import MatchState
        result = MatchState.infer("bournemouth - manchester united", breakdown="bahis;preview")
        assert result == "upcoming"

    def test_upcoming_from_breakdown_muhtemel_11(self):
        from sports.match_state import MatchState
        result = MatchState.infer("cagliari - napoli", breakdown="napoli;muhtemel 11")
        assert result == "upcoming"

    def test_finished_from_title(self):
        from sports.match_state import MatchState
        result = MatchState.infer("cagliari - napoli özeti")
        assert result == "finished"

    def test_live_from_title(self):
        from sports.match_state import MatchState
        result = MatchState.infer("galatasaray fenerbahçe canlı")
        assert result == "live"

    def test_unknown_without_signals(self):
        from sports.match_state import MatchState
        result = MatchState.infer("villarreal - real sociedad")
        assert result == "unknown"

    def test_recency_heuristic_upcoming(self):
        """A match-format trend started 2 hours ago should be 'upcoming'."""
        from sports.match_state import MatchState
        from datetime import datetime, timezone, timedelta
        started = (datetime.now(timezone.utc) - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        result = MatchState.infer("bournemouth - manchester united", started_at=started)
        assert result == "upcoming"

    def test_old_trend_stays_unknown(self):
        """A match-format trend started 20 hours ago should remain 'unknown'."""
        from sports.match_state import MatchState
        from datetime import datetime, timezone, timedelta
        started = (datetime.now(timezone.utc) - timedelta(hours=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
        result = MatchState.infer("bournemouth - manchester united", started_at=started)
        assert result == "unknown"

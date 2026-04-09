import pytest
from core.models.sports_match_packet import SportsMatchPacket
from video_functions.ai_models_match_prediction.scenario_generator import ScenarioGenerator
from video_functions.ai_models_match_prediction.script_builder import ScriptBuilder
from video_functions.ai_models_match_prediction.overlay_planner import OverlayPlanner
from video_functions.ai_models_match_prediction.asset_query_builder import AssetQueryBuilder
from video_functions.ai_models_match_prediction.tts_plan_builder import TTSPlanBuilder
from video_functions.ai_models_match_prediction.package_builder import PackageBuilder


# ── Fixture helpers ───────────────────────────────────────────────────────────

def _pkt(**kw):
    defaults = dict(
        packet_id="pkt_001", run_id="run_test", trend_id="gt_aaa",
        source_title="Galatasaray - Fenerbahçe",
        team_a="Galatasaray", team_b="Fenerbahçe",
        sport_type="football", detection_type="full_match",
        match_state="upcoming", confidence=0.85, parse_confidence=0.9,
        packet_quality="high",
    )
    defaults.update(kw)
    return SportsMatchPacket(**defaults)


# ── Scenario Generation ───────────────────────────────────────────────────────

class TestScenarioGenerator:
    def test_exactly_four_labels(self):
        out = ScenarioGenerator.generate(_pkt(), "tr")
        assert [o.label for o in out] == ["ChatGPT", "Gemini", "Claude", "Grok"]

    def test_all_scores_distinct(self):
        out = ScenarioGenerator.generate(_pkt(), "tr")
        scores = [o.score_guess for o in out]
        assert len(set(scores)) > 1, "All 4 AIs must not share the same score"

    def test_derby_context_activates(self):
        derby = _pkt(source_title="Galatasaray Fenerbahçe derbisi")
        out   = ScenarioGenerator.generate(derby, "tr")
        assert all(o.rationale_line for o in out)

    def test_english_rationales_differ(self):
        tr_out = ScenarioGenerator.generate(_pkt(), "tr")
        en_out = ScenarioGenerator.generate(_pkt(), "en")
        # English rationale should not contain Turkish characters
        for o in en_out:
            assert "ı" not in o.rationale_line, "English rationale must not contain Turkish characters"

    def test_winner_matches_score_direction(self):
        out = ScenarioGenerator.generate(_pkt(), "tr")
        for o in out:
            ga, gb = map(int, o.score_guess.split("-"))
            if ga > gb:
                assert o.winner_guess == "Galatasaray"
            elif gb > ga:
                assert o.winner_guess == "Fenerbahçe"
            else:
                assert "Beraberlik" in o.winner_guess or "Draw" in o.winner_guess


# ── Overlay Plan ──────────────────────────────────────────────────────────────

class TestOverlayPlanner:
    def test_regions_present(self):
        ai = ScenarioGenerator.generate(_pkt(), "tr")
        ov = OverlayPlanner.plan(_pkt(), ai)
        assert "regions" in ov
        for key in ["top_header", "center_score_zone", "final_board_zone"]:
            assert key in ov["regions"]

    def test_all_ai_cards_present(self):
        ai = ScenarioGenerator.generate(_pkt(), "tr")
        ov = OverlayPlanner.plan(_pkt(), ai)
        for label in ["chatgpt", "gemini", "claude", "grok"]:
            assert f"ai_card_{label}" in ov["layers"]

    def test_card_has_timing(self):
        ai = ScenarioGenerator.generate(_pkt(), "tr")
        ov = OverlayPlanner.plan(_pkt(), ai)
        card = ov["layers"]["ai_card_chatgpt"]
        assert "visible_from_ms" in card
        assert isinstance(card["visible_from_ms"], int)

    def test_comparison_board_after_all_cards(self):
        ai = ScenarioGenerator.generate(_pkt(), "tr")
        ov = OverlayPlanner.plan(_pkt(), ai)
        board_start = ov["layers"]["comparison_board"]["visible_from_ms"]
        last_card   = ov["layers"]["ai_card_grok"]["visible_until_ms"]
        assert board_start >= last_card


# ── Asset Query Plan ──────────────────────────────────────────────────────────

class TestAssetQueryBuilder:
    def test_rich_buckets_present(self):
        assets = AssetQueryBuilder.build(_pkt(), "tr")
        for bucket in ["celebration", "pressure", "training", "stadium", "fans", "coach", "player_hero"]:
            assert bucket in assets["team_a"]
            assert len(assets["team_a"][bucket]) >= 2

    def test_minimum_query_count(self):
        assets = AssetQueryBuilder.build(_pkt(), "tr")
        assert assets["meta"]["query_count_estimate"] >= 30

    def test_english_queries(self):
        assets = AssetQueryBuilder.build(_pkt(), "en")
        sample = assets["team_a"]["celebration"][0]
        assert "gol" not in sample.lower(), "English queries must not contain Turkish"


# ── TTS Plan ─────────────────────────────────────────────────────────────────

class TestTTSPlanBuilder:
    def _make_tts(self, lang="tr"):
        pkt    = _pkt()
        ai     = ScenarioGenerator.generate(pkt, lang)
        script = ScriptBuilder.build(pkt, ai, lang)
        return TTSPlanBuilder.build(script["segments"], lang)

    def test_chatterbox_flags(self):
        tts = self._make_tts()
        assert tts["chatterbox_compatible"] is True
        assert tts["multilingual_ready"]    is True

    def test_six_segments(self):
        tts = self._make_tts()
        assert len(tts["segments"]) == 6   # intro + 4 predictions + outro

    def test_grok_is_intense(self):
        tts = self._make_tts()
        grok_seg = next(s for s in tts["segments"] if s["speaker_label"] == "Grok")
        assert grok_seg["energy_level"] == "intense"
        assert grok_seg["speed_multiplier"] > 1.0

    def test_emphasis_words_captured(self):
        tts = self._make_tts()
        pred_segs = [s for s in tts["segments"] if s["segment_role"] == "prediction_block"]
        for seg in pred_segs:
            assert len(seg["emphasis_words"]) >= 1


# ── Package Builder Validation ────────────────────────────────────────────────

class TestPackageBuilder:
    def test_valid_package_built(self):
        vfp = PackageBuilder.build(_pkt(), "run_test", "tr", "TR")
        assert vfp is not None
        assert vfp.metadata["motion_ready"]  is True
        assert vfp.metadata["tts_ready"]     is True
        assert vfp.metadata["asset_ready"]   is True
        assert vfp.metadata["function_version"] == "1.1.0"

    def test_context_type_recorded(self):
        vfp = PackageBuilder.build(_pkt(), "run_test")
        assert vfp.metadata["match_context_type"] in [
            "derby", "rivalry", "balanced", "clear_match", "low_confidence"
        ]

    def test_wrong_sport_rejected(self):
        assert PackageBuilder.build(_pkt(sport_type="basketball"), "r") is None

    def test_live_match_rejected(self):
        assert PackageBuilder.build(_pkt(match_state="live"), "r") is None

    def test_single_team_rejected(self):
        assert PackageBuilder.build(_pkt(detection_type="single_team_event"), "r") is None

    def test_english_package(self):
        vfp = PackageBuilder.build(_pkt(), "run_test", "en", "UK")
        assert vfp.language == "en"
        assert "We asked" in vfp.intro_hook

from typing import Optional
import hashlib
from core.models.sports_match_packet import SportsMatchPacket
from core.models.video_function_package import VideoFunctionPackage
from .function_spec import AIModelsMatchPredictionSpec as Spec
from .scenario_generator import ScenarioGenerator, _context_type
from .script_builder import ScriptBuilder
from .overlay_planner import OverlayPlanner
from .motion_blueprint_builder import MotionBlueprintBuilder
from .asset_query_builder import AssetQueryBuilder
from .tts_plan_builder import TTSPlanBuilder


class PackageBuilder:
    """
    Assembles a complete, deterministic VideoFunctionPackage from a
    SportsMatchPacket that satisfies the function's validity rules.

    Returns None for any packet that fails validation.
    All sub-builders are stateless and side-effect-free.
    """

    @staticmethod
    def build(
        packet: SportsMatchPacket,
        run_id: str,
        language: str = Spec.DEFAULT_LANGUAGE,
        market:   str = "TR",
    ) -> Optional[VideoFunctionPackage]:

        # ── Validation gate ───────────────────────────────────────────────────
        if packet.sport_type     != Spec.VALID_SPORT:      return None
        if packet.detection_type != Spec.VALID_DETECTION:  return None
        if packet.match_state    != Spec.VALID_STATE:       return None

        ctx = _context_type(packet)

        # ── Sub-plan assembly ─────────────────────────────────────────────────
        ai_packets  = ScenarioGenerator.generate(packet, language)
        script_data = ScriptBuilder.build(packet, ai_packets, language)
        overlay     = OverlayPlanner.plan(packet, ai_packets)
        motion      = MotionBlueprintBuilder.build()
        assets      = AssetQueryBuilder.build(packet, language)
        tts         = TTSPlanBuilder.build(script_data["segments"], language)

        package_id = f"vfp_{hashlib.md5(packet.packet_id.encode()).hexdigest()[:8]}"

        return VideoFunctionPackage(
            package_id       = package_id,
            run_id           = run_id,
            source_packet_id = packet.packet_id,
            function_name    = Spec.NAME,
            sport_type       = packet.sport_type,
            language         = language,
            market           = market,
            title_context    = {
                "team_a":      packet.team_a or "",
                "team_b":      packet.team_b or "",
                "match_state": packet.match_state,
            },
            intro_hook       = script_data["intro_hook"],
            ai_predictions   = ai_packets,
            outro_cta        = script_data["outro_cta"],
            script_segments  = script_data["segments"],
            overlay_plan     = overlay,
            motion_blueprint = motion,
            asset_plan       = assets,
            tts_plan         = tts,
            metadata         = {
                "function_version":         Spec.VERSION,
                "language":                 language,
                "market":                   market,
                "scenario_generation_mode": "deterministic_context_aware",
                "match_context_type":       ctx,
                "match_confidence":         packet.confidence,
                "parse_confidence":         packet.parse_confidence,
                "packet_quality":           packet.packet_quality,
                "motion_ready":             True,
                "tts_ready":                True,
                "asset_ready":              True,
            },
        )

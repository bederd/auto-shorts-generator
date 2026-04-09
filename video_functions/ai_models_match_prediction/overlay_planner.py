from typing import Dict, Any, List
from core.models.sports_match_packet import SportsMatchPacket
from core.models.ai_model_prediction_packet import AIModelPredictionPacket

# Logical layout regions (compositor-addressable)
REGIONS: Dict[str, Dict[str, str]] = {
    "top_header":        {"x": "0%",  "y": "0%",  "w": "100%", "h": "12%"},
    "left_team_zone":    {"x": "0%",  "y": "15%", "w": "42%",  "h": "30%"},
    "right_team_zone":   {"x": "58%", "y": "15%", "w": "42%",  "h": "30%"},
    "center_score_zone": {"x": "30%", "y": "15%", "w": "40%",  "h": "30%"},
    "ai_label_zone":     {"x": "5%",  "y": "48%", "w": "90%",  "h": "12%"},
    "ai_score_zone":     {"x": "20%", "y": "60%", "w": "60%",  "h": "18%"},
    "lower_caption_zone":{"x": "5%",  "y": "82%", "w": "90%",  "h": "10%"},
    "final_board_zone":  {"x": "0%",  "y": "10%", "w": "100%", "h": "80%"},
}

_CARD_ANIMATIONS = {
    "ChatGPT": "fade_up_clean",
    "Gemini":  "swipe_from_left",
    "Claude":  "dissolve_typewriter",
    "Grok":    "glitch_slam",
}

def _ai_card_start_ms(index: int) -> int:
    return 4000 + index * 3500   # after intro (2500) + placeholder (1500)


class OverlayPlanner:
    """
    Returns a compositor-consumable layer dictionary.

    Each layer has:
      - role: persistent | transient | animated
      - region: one of REGIONS keys
      - content: text or dict
      - visible_from_ms / visible_until_ms
      - animation: entry animation name
      - layer_priority: z-order hint
    """

    @staticmethod
    def plan(packet: SportsMatchPacket,
             ai_packets: List[AIModelPredictionPacket]) -> Dict[str, Any]:
        ta = packet.team_a or "Team A"
        tb = packet.team_b or "Team B"
        n  = len(ai_packets)
        final_board_start = _ai_card_start_ms(n)

        layers: Dict[str, Any] = {

            # ── Persistent match branding ────────────────────────────────
            "match_header": {
                "role": "persistent",
                "region": "top_header",
                "content": f"{ta}  vs  {tb}",
                "style": "bold_caps",
                "layer_priority": 10,
                "visible_from_ms": 0,
                "visible_until_ms": "end",
                "animation": "fade_in",
            },
            "team_a_logo": {
                "role": "persistent",
                "region": "left_team_zone",
                "content": f"{ta} logo",
                "layer_priority": 5,
                "visible_from_ms": 0,
                "visible_until_ms": "end",
                "animation": "slide_from_left",
            },
            "team_b_logo": {
                "role": "persistent",
                "region": "right_team_zone",
                "content": f"{tb} logo",
                "layer_priority": 5,
                "visible_from_ms": 0,
                "visible_until_ms": "end",
                "animation": "slide_from_right",
            },

            # ── Suspense placeholder ─────────────────────────────────────
            "score_placeholder": {
                "role": "transient",
                "region": "center_score_zone",
                "content": "? – ?",
                "style": "giant_bold_muted",
                "layer_priority": 6,
                "visible_from_ms": 2500,
                "visible_until_ms": 4000,
                "animation": "count_scroll_in",
                "pattern_role": "Open Loop Question — before any AI reveals",
            },
        }

        # ── Per-AI transient cards ────────────────────────────────────────
        for i, p in enumerate(ai_packets):
            start = _ai_card_start_ms(i)
            layers[f"ai_card_{p.label.lower()}"] = {
                "role": "transient",
                "region": "ai_label_zone",
                "label": p.label,
                "score_region": "ai_score_zone",
                "content": {
                    "label":          p.label,
                    "score":          p.score_guess,
                    "winner":         p.winner_guess,
                    "rationale_line": p.rationale_line,
                    "visual_hint":    p.visual_hint,
                },
                "layer_priority": 20 + i,
                "visible_from_ms":  start,
                "visible_until_ms": start + 3500,
                "animation": _CARD_ANIMATIONS.get(p.label, "fade_in"),
                "score_reveal_delay_ms": 800,
            }

        # ── Final comparison board ────────────────────────────────────────
        layers["comparison_board"] = {
            "role": "animated",
            "region": "final_board_zone",
            "layout": "2x2_grid",
            "content": {p.label: p.score_guess for p in ai_packets},
            "layer_priority": 30,
            "visible_from_ms":  final_board_start,
            "visible_until_ms": final_board_start + 4000,
            "animation": "quad_snap_reveal",
            "pattern_role": "Visual Metaphor — jury verdict moment",
        }

        # ── CTA ──────────────────────────────────────────────────────────
        layers["cta_caption"] = {
            "role": "transient",
            "region": "lower_caption_zone",
            "content": "Hangisi tutacak? 👇",
            "style": "bold_accent",
            "layer_priority": 35,
            "visible_from_ms":  final_board_start + 2000,
            "visible_until_ms": "end",
            "animation": "rise_and_pulse",
            "pattern_role": "Audience invitation — opens participation loop",
        }

        return {"regions": REGIONS, "layers": layers,
                "total_layer_count": len(layers)}

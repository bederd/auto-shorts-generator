from typing import Dict, Any

class MotionBlueprintBuilder:
    """
    Produces a renderer-addressable motion blueprint.
    Motion is a storytelling tool here — it creates tension, reveals, and payoffs.

    Viral pattern stack applied:
      - Open Loop Question  → ? placeholder builds suspense
      - Wait For It Payoff  → staggered reveals, each card held before next
      - Rapid Opinion Poll  → quick successive AI blocks, distinct motion per label
      - Process Loop        → repeating card-in/score-pop pattern keeps eyes on screen
      - Visual Metaphor     → final board snap = verdict delivered simultaneously
    """

    @staticmethod
    def build() -> Dict[str, Any]:
        return {
            "core_concept": "Rapid Opinion Poll → Score Reveal Payoff → Final Verdict Board",
            "pattern_stack": [
                "Open Loop Question",
                "Wait For It Payoff",
                "Rapid Opinion Poll",
                "Process Loop",
                "Visual Metaphor"
            ],
            "global_settings": {
                "aspect_ratio": "9:16",
                "fps": 30,
                "total_duration_hint_seconds": 28,
                "background_style": "dark_gradient_with_team_color_accents"
            },
            "scenes": [
                {
                    "scene_key": "intro_logo_entrance",
                    "name": "Intro — Team VS Team",
                    "duration_hint_ms": 2500,
                    "motion": "Both team logos slide in from opposite sides. Collision stop-bounce at center. VS text bursts in with scale+opacity pop. Background pulse synced to audio beat.",
                    "score_state": None,
                    "tension_level": "rising",
                    "pattern_role": "Open Loop Question — audience wonders who wins"
                },
                {
                    "scene_key": "question_placeholder_reveal",
                    "name": "Central ? – ? Placeholder",
                    "duration_hint_ms": 1500,
                    "motion": "Large '?' characters count-scroll into place. Subtle glitch flash. Hold for 800ms to create anticipation gap.",
                    "score_state": "hidden",
                    "tension_level": "peak_suspense",
                    "pattern_role": "Open Loop Question — score is unknown, loop is open"
                },
                {
                    "scene_key": "chatgpt_card",
                    "name": "ChatGPT Prediction Block",
                    "duration_hint_ms": 3500,
                    "motion": "Card fades up cleanly from bottom third. ChatGPT logo scales in with confidence. Score digits roll up individually (like a slot machine settling). Rationale text appears left-to-right.",
                    "score_state": "revealed",
                    "score_reveal_style": "digit_roll_up",
                    "motion_flavor": "clean_confident",
                    "persona_visual": "green_checkmark_accent",
                    "tension_level": "medium",
                    "pattern_role": "Rapid Opinion Poll — first verdict delivered"
                },
                {
                    "scene_key": "gemini_card",
                    "name": "Gemini Prediction Block",
                    "duration_hint_ms": 3500,
                    "motion": "Card swipes in from left edge. Gemini logo spins 360° into lock position. Score appears as a balanced scale metaphor before resolving to digits. Rationale fades in.",
                    "score_state": "revealed",
                    "score_reveal_style": "scale_balance_to_digits",
                    "motion_flavor": "fluid_measured",
                    "persona_visual": "blue_gradient_scale_icon",
                    "tension_level": "medium_low",
                    "pattern_role": "Rapid Opinion Poll — cautious data voice"
                },
                {
                    "scene_key": "claude_card",
                    "name": "Claude Prediction Block",
                    "duration_hint_ms": 3500,
                    "motion": "Card dissolves in with minimal animation. Score revealed with typewriter effect char-by-char. Rationale appears with same typewriter style. Elegant, restrained hold before exit.",
                    "score_state": "revealed",
                    "score_reveal_style": "typewriter_char_by_char",
                    "motion_flavor": "minimalist_restrained",
                    "persona_visual": "white_minimal_monochrome",
                    "tension_level": "low",
                    "pattern_role": "Rapid Opinion Poll — thoughtful quiet voice"
                },
                {
                    "scene_key": "grok_card",
                    "name": "Grok Prediction Block",
                    "duration_hint_ms": 4000,
                    "motion": "Glitch flash precedes card entrance. Card shakes into position. Score slams in with screen micro-shake. Bold upset rationale fires in letter-by-letter at speed. Brief red pulse on upset team name.",
                    "score_state": "revealed",
                    "score_reveal_style": "slam_with_screen_shake",
                    "motion_flavor": "aggressive_glitch",
                    "persona_visual": "red_fire_glow_accent",
                    "tension_level": "peak_disruption",
                    "pattern_role": "Wait For It Payoff — most extreme prediction held for last"
                },
                {
                    "scene_key": "final_comparison_board",
                    "name": "4-Model Side-by-Side Board",
                    "duration_hint_ms": 4000,
                    "motion": "4-way split-screen snaps in simultaneously. Each quadrant holds its logo + score. A subtle sweep line passes across all four. All four scores visible at once for maximum comparison impact.",
                    "score_state": "all_visible",
                    "motion_flavor": "quad_snap_reveal",
                    "tension_level": "verdict_landing",
                    "pattern_role": "Visual Metaphor — jury verdict moment, scores side by side"
                },
                {
                    "scene_key": "cta_outro",
                    "name": "CTA — Which AI Will Be Right?",
                    "duration_hint_ms": 3000,
                    "motion": "CTA text rises from bottom. Arrow pulse draws eye downward (toward comment area). Hold for 2.5s minimum. Subtle background loop continues.",
                    "score_state": None,
                    "motion_flavor": "pulse_hold",
                    "tension_level": "inclusive",
                    "pattern_role": "Open Loop Question finale — audience decides"
                }
            ]
        }

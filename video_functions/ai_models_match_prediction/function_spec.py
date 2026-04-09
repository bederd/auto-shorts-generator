"""
Function: ai_models_match_prediction_v1
=======================================

PURPOSE
-------
Produce a complete, renderer-ready pre-render package for a faceless short-form
sports video where 4 AI labels (ChatGPT, Gemini, Claude, Grok) each offer
a distinct match prediction, shaped by a Prediction Format / Rapid Opinion Poll
viral content pattern stack.

INPUT VALIDITY RULES
--------------------
  sport_type    == "football"
  detection_type == "full_match"
  match_state   == "upcoming"

All three must be satisfied. Any other combination produces None.

WHY MOTION IS FIRST-CLASS
--------------------------
Motion is not decoration — it IS the tension and hook mechanism.
Without deliberate reveal ordering each scene has a defined pattern_role:
  - Open Loop Question  -> ? placeholder builds suspense before any score shows
  - Wait For It Payoff  -> Grok's upset is held last; 3 safe verdicts build pressure
  - Rapid Opinion Poll  -> 4 quick cards keeps the engagement loop tight
  - Process Loop        -> repeat card-in / score-pop keeps eyes on screen
  - Visual Metaphor     -> final 4-way board = jury verdict moment

WHY AI NAMES ARE FIXED
-----------------------
ChatGPT / Gemini / Claude / Grok are cultural shorthand that drive curiosity
and share-rate. They must never be renamed without a deliberate product decision.

SCENARIO GENERATION
-------------------
No external APIs are called. A deterministic Python method classifies match
context (derby, rivalry, balanced, clear_match, low_confidence) then selects
from pooled scorelines and rationale variants per persona. All 4 are distinct.

LOCALIZATION
------------
  default_language = "tr"
  supported_now    = ["tr"]
  planned          = ["en"]
All string builders accept language="tr"|"en". Turkish is primary market.

CHATTERBOX TTS PLANNING
------------------------
tts_plan is a Chatterbox-compatible spec:
  - global_voice_profile, language, chatterbox_compatible flags
  - per segment: chatterbox_emotion_hint, chatterbox_voice_hint,
    speed_multiplier, emphasis_words, delivery_style, pacing, pauses
No audio is generated here. A future TTS runner iterates tts_plan["segments"].

ASSET PLANNING
--------------
AssetQueryBuilder produces 12+ grouped intent buckets (celebration, pressure,
stadium, rivalry, crowd, coach, player_hero) for both teams.
Target: 20+ candidate queries to feed image/video search later.

PACKAGE TRACEABILITY
--------------------
metadata includes: function_version, language, market,
scenario_generation_mode, match_context_type, match_confidence,
parse_confidence, packet_quality, motion_ready, tts_ready, asset_ready.
"""

class AIModelsMatchPredictionSpec:
    NAME = "ai_models_match_prediction_v1"
    VERSION = "1.1.0"
    VALID_SPORT = "football"
    VALID_DETECTION = "full_match"
    VALID_STATE = "upcoming"
    SUPPORTED_LANGUAGES = ["tr", "en"]
    DEFAULT_LANGUAGE = "tr"

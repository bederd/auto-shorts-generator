from typing import Dict, Any, List, Optional

# Speed multipliers per energy level
_SPEED: Dict[str, float] = {
    "hype":        1.15,
    "confident":   1.00,
    "analytical":  0.95,
    "decisive":    0.92,
    "intense":     1.20,
    "questioning": 0.88,
    "neutral":     1.00,
}

# Per-model delivery style directions (for voice director or future prompt injection)
_DELIVERY: Dict[str, str] = {
    "ChatGPT": "assertive and punchy — commit clearly to the score; no hedging",
    "Gemini":  "measured, data-like — slight downward inflection on draw verdict",
    "Claude":  "quiet and deliberate — near-whisper on rationale line; slow down",
    "Grok":    "rising pitch, energy climax on upset score — punch it and let it land",
}

# Chatterbox emotion hints per model
_EMOTION: Dict[str, str] = {
    "ChatGPT": "confident",
    "Gemini":  "neutral",
    "Claude":  "calm",
    "Grok":    "excited",
}

# Chatterbox voice profile hints per segment role
_VOICE_HINT: Dict[str, str] = {
    "intro":            "sports_announcer_male_hype",
    "prediction_block": "commentator_calm",
    "outro_cta":        "sports_announcer_male_warm",
}


class TTSPlanBuilder:
    """
    Produces a Chatterbox-compatible narration specification per segment.

    Does NOT generate audio. Future TTS runner iterates tts_plan['segments']
    and passes each entry to Chatterbox.

    Field compatibility:
      chatterbox_emotion_hint  -> Chatterbox emotional conditioning
      chatterbox_voice_hint    -> voice profile selector
      speed_multiplier         -> playback rate hint
      emphasis_words           -> words to stress
      pause_before_ms / pause_after_ms -> inter-segment pacing
    """

    @staticmethod
    def build(script_segments: List[Dict[str, Any]], language: str = "tr") -> Dict[str, Any]:
        segments: List[Dict[str, Any]] = []

        for i, seg in enumerate(script_segments):
            stype = seg.get("type", "neutral")
            model = seg.get("model") or ""
            text  = seg.get("text", "")

            # Energy level
            if stype == "intro":
                energy = "hype"
            elif stype == "outro_cta":
                energy = "questioning"
            elif model == "ChatGPT":
                energy = "confident"
            elif model == "Gemini":
                energy = "analytical"
            elif model == "Claude":
                energy = "decisive"
            elif model == "Grok":
                energy = "intense"
            else:
                energy = "neutral"

            # Emphasis candidates: score tokens (contain digits) + model name
            emphasis = [w.rstrip(".,!") for w in text.split() if any(c.isdigit() for c in w)]
            if model:
                emphasis = [model] + emphasis

            segments.append({
                "segment_index":          i,
                "segment_role":           stype,
                "speaker_label":          model or "narrator",
                "text":                   text,
                "language":               language,
                "energy_level":           energy,
                "delivery_style":         _DELIVERY.get(model, "natural sports read"),
                "chatterbox_emotion_hint":_EMOTION.get(model, "neutral"),
                "chatterbox_voice_hint":  _VOICE_HINT.get(stype, "commentator_calm"),
                "speed_multiplier":       _SPEED.get(energy, 1.0),
                "pacing":                 "fast" if energy in ("hype", "intense") else "standard",
                "pause_before_ms":        300 if stype == "prediction_block" else 0,
                "pause_after_ms":         700 if stype == "intro" else 450 if stype == "outro_cta" else 220,
                "emphasis_words":         emphasis,
                "pronunciation_notes":    None,
            })

        return {
            "global_voice_profile":  "male_sports_announcer_modern",
            "language":              language,
            "chatterbox_compatible": True,
            "multilingual_ready":    True,
            "segments":              segments,
        }

from typing import List, Tuple
from core.models.ai_model_prediction_packet import AIModelPredictionPacket
from core.models.sports_match_packet import SportsMatchPacket

# ── Context classification ────────────────────────────────────────────────────

DERBY_KEYWORDS = ["derbi", "derby", "clasico", "klasik"]
RIVALRY_PAIRS: List[Tuple[str, str]] = [
    ("galatasaray", "fenerbahce"), ("galatasaray", "fenerbahçe"),
    ("galatasaray", "besiktas"),   ("galatasaray", "beşiktaş"),
    ("fenerbahce",  "besiktas"),   ("fenerbahçe",  "beşiktaş"),
    ("real madrid", "barcelona"),
    ("liverpool",   "manchester"),
    ("arsenal",     "tottenham"),
]

def _context_type(packet: SportsMatchPacket) -> str:
    title = (packet.source_title or "").lower()
    ta    = (packet.team_a or "").lower()
    tb    = (packet.team_b or "").lower()

    if any(k in title for k in DERBY_KEYWORDS):
        return "derby"

    for a, b in RIVALRY_PAIRS:
        if (a in ta or a in tb) and (b in ta or b in tb):
            return "rivalry"

    if packet.confidence < 0.5:
        return "low_confidence"

    if packet.confidence >= 0.75 and packet.parse_confidence >= 0.8:
        return "clear_match"

    return "balanced"


# ── Scoreline pools (2 variants per persona per context) ──────────────────────

_SCORES = {
    "derby":          {"chatgpt":("2-1","1-1"), "gemini":("1-1","0-0"), "claude":("1-0","1-1"), "grok":("0-2","1-3")},
    "rivalry":        {"chatgpt":("2-1","2-0"), "gemini":("1-1","1-0"), "claude":("1-0","0-0"), "grok":("0-2","1-2")},
    "clear_match":    {"chatgpt":("2-0","2-1"), "gemini":("1-1","1-0"), "claude":("2-0","1-0"), "grok":("0-3","0-2")},
    "low_confidence": {"chatgpt":("1-1","1-0"), "gemini":("0-0","1-1"), "claude":("0-1","1-1"), "grok":("2-0","0-2")},
    "balanced":       {"chatgpt":("2-1","1-0"), "gemini":("1-1","0-0"), "claude":("1-0","1-1"), "grok":("0-2","3-1")},
}

# ── Rationale library ─────────────────────────────────────────────────────────

_RAT = {
    "tr": {
        "derby": {
            "chatgpt": ("{a} derbide psikolojik üstünlüğü elinde tutuyor.", "{a} form avantajıyla geliyor."),
            "gemini":  ("Derbi maçları sürprizlere gebe.", "İki takım da temkinli oynayacak."),
            "claude":  ("Derbi baskısı net galibiyeti engeller.", "Tek hata belirleyici olacak."),
            "grok":    ("{b} bu sürprizi yaşatır!", "Kontrataklarla {b} kazanabilir."),
        },
        "rivalry": {
            "chatgpt": ("{a} tarihi rekabetin belirleyeni.", "{a} için kritik bir köprü maçı."),
            "gemini":  ("Rekabet dengeyi ön plana çıkarır.", "Beraberlik makul bir senaryo."),
            "claude":  ("Tempo düşük, gol sayısı az olacak.", "İki takım birbirini iyi tanıyor."),
            "grok":    ("{b} bu rekabette büyük sürprizi yaratabilir.", "{b} sıradan oynamaz."),
        },
        "balanced": {
            "chatgpt": ("{a} saha avantajıyla öne geçiyor.", "Form tablosu {a}'yı işaret ediyor."),
            "gemini":  ("Güçler neredeyse eşit görünüyor.", "Beraberlik tabloya uygun."),
            "claude":  ("Az gollü, gergin bir maç bekleniyor.", "Tek gol fark maçı belirler."),
            "grok":    ("Sürpriz! {b} ezber bozacak.", "{b} kontrataklarla yıkacak."),
        },
        "clear_match": {
            "chatgpt": ("{a} açık ara favorisi.", "Baskın oyun {a}'nın."),
            "gemini":  ("Hakim olsa da beraberlik riski var.", "Her şey garantili değil."),
            "claude":  ("{a} temkinli şekilde galibiyete yürüyecek.", "Düşük riskli, emin adımlar."),
            "grok":    ("{b} baskıyı zamanında kırar!", "Sürpriz her zaman kapıda."),
        },
        "low_confidence": {
            "chatgpt": ("Veri yetersiz ama {a} küçük avantajda.", "İnce hesap maçı olabilir."),
            "gemini":  ("Belirsizlik yüksek, beraberlik mantıklı.", "Net favoriden söz etmek zor."),
            "claude":  ("Sınırlı veriyle en güvenli tahmin bu.", "Temkinli bir öngörü."),
            "grok":    ("Belirsizlikte sürpriz kaynaklıdır!", "İşte bu yüzden Grok farklı düşünür."),
        },
    },
    "en": {
        "derby": {
            "chatgpt": ("{a} holds the psychological edge.", "{a} arrives in better form."),
            "gemini":  ("Derbies are unpredictable.", "Both sides will be cautious."),
            "claude":  ("Derby pressure prevents a clear winner.", "One mistake decides it."),
            "grok":    ("{b} pulls off the shock!", "{b} exploits counters to win."),
        },
        "rivalry": {
            "chatgpt": ("{a} is the rivalry's defining force.", "{a} faces a critical bridge match."),
            "gemini":  ("Rivalry brings balance to the fore.", "A draw is a fair scenario."),
            "claude":  ("Low tempo, few goals.", "Both sides know each other well."),
            "grok":    ("{b} can create the big surprise.", "{b} never plays an ordinary game."),
        },
        "balanced": {
            "chatgpt": ("{a} carries home advantage.", "Form points to {a}."),
            "gemini":  ("Forces look nearly even.", "A draw is on the table."),
            "claude":  ("A tight, low-scoring affair.", "One goal will settle this."),
            "grok":    ("Upset! {b} breaks the pattern.", "{b} counters their way through."),
        },
        "clear_match": {
            "chatgpt": ("{a} is the clear favourite.", "{a} has been dominant."),
            "gemini":  ("Even favourites can drop points.", "A draw isn't impossible."),
            "claude":  ("{a} grinds out a careful win.", "Low risk, sure-footed."),
            "grok":    ("{b} will shock everyone!", "The upset is always possible."),
        },
        "low_confidence": {
            "chatgpt": ("Thin data, but {a} has a slight edge.", "A narrow outcome expected."),
            "gemini":  ("High uncertainty — draw is logical.", "Hard to name a clear favourite."),
            "claude":  ("Best call with limited data.", "Cautious and modest prediction."),
            "grok":    ("Uncertainty breeds upsets!", "That's why Grok thinks differently."),
        },
    },
}

def _rationale(lang: str, ctx: str, persona: str, ta: str, tb: str, idx: int) -> str:
    bucket = _RAT.get(lang, _RAT["tr"])
    ctx_b  = bucket.get(ctx, bucket.get("balanced", {}))
    variants = ctx_b.get(persona, ("{a} is expected to win.",))
    return variants[idx % len(variants)].format(a=ta, b=tb)


def _winner(score: str, ta: str, tb: str, lang: str) -> str:
    try:
        ga, gb = int(score.split("-")[0]), int(score.split("-")[1])
        if ga > gb: return ta
        if gb > ga: return tb
        return "Beraberlik" if lang == "tr" else "Draw"
    except Exception:
        return ta


# ── Public API ────────────────────────────────────────────────────────────────

class ScenarioGenerator:
    """
    Produces exactly 4 distinct AI-labelled prediction packets without
    calling any external model APIs.  Context classification drives
    scoreline pool selection.
    """

    @staticmethod
    def generate(packet: SportsMatchPacket, language: str = "tr") -> List[AIModelPredictionPacket]:
        ta   = packet.team_a or ("Ev Sahibi" if language == "tr" else "Home Team")
        tb   = packet.team_b or ("Deplasman" if language == "tr" else "Away Team")
        ctx  = _context_type(packet)
        pool = _SCORES.get(ctx, _SCORES["balanced"])
        idx  = abs(hash(packet.trend_id)) % 2

        personas = [
            ("ChatGPT", "chatgpt", "Balanced Data",        "favorite",   "Clean green check, bold score font"),
            ("Gemini",  "gemini",  "Cautious Analyst",     "cautious",   "Blue scale icon, measured typography"),
            ("Claude",  "claude",  "Restrained Strategist","low_chaos",  "Monochrome minimal, typewriter reveal"),
            ("Grok",    "grok",    "Bold Challenger",      "upset",      "Red glitch accent, screen-shake score"),
        ]
        confidence_map = {"chatgpt": "High", "gemini": "Medium", "claude": "Medium", "grok": "Bold"}

        return [
            AIModelPredictionPacket(
                label=label,
                persona_type=ptype,
                winner_guess=_winner(pool[key][idx], ta, tb, language),
                score_guess=pool[key][idx],
                rationale_line=_rationale(language, ctx, key, ta, tb, idx),
                confidence_label=confidence_map[key],
                scenario_type=stype,
                visual_hint=vhint,
            )
            for label, key, ptype, stype, vhint in personas
        ]

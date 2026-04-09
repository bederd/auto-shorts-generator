"""
sport_type_inferer.py

Determines the sport type from a trend title + optional breakdown context.

PRIORITY ORDER (first match wins, most specific first):
  1. Basketball signals — CHECKED FIRST so 'fenerbahçe beko' / euroleague
     contexts are not misclassified as football.
  2. Football signals   — broad coverage of European league club names.
  3. Other sports       — tennis, motorsport, basketball variants, etc.
  4. Unknown           — no confident signal found.

BASKETBALL VS FOOTBALL DISAMBIGUATION:
  A club name alone (e.g. 'fenerbahçe') is football by default, BUT if
  basketball-specific context appears anywhere (title or breakdown), it wins.
  Examples confirmed from live GT TR data:
    fenerbahçe - olimpia milano + breakdown:euroleague  → basketball
    fenerbahçe haberleri                                → football (no basket signal)
    bournemouth - manchester united                     → football (PL clubs)
"""

from typing import Optional
from core.utils.logger import get_logger

logger = get_logger(__name__)


class SportTypeInferer:

    # ── Basketball — MUST be checked before football ──────────────────────────
    # These are definitive basketball signals. If ANY appear in title+breakdown,
    # the trend is basketball regardless of club name.
    _BASKETBALL_DEFINITIVE = [
        "euroleague", "euro league",
        "nba",
        "beko",          # Fenerbahçe Beko is the basketball club
        "basketbol",
        "basketball",
        "lakers", "celtics", "warriors", "knicks", "bulls", "heat", "nets",
        "olimpia milano",   # EuroLeague club — not a football team
        "real madrid baloncesto",
        "anadolu efes",     # Turkish basketball club
        "galatasaray nef",  # Turkish basketball club suffix
        "panathinaikos",    # EuroLeague basketball club
        "cska",             # EuroLeague basketball club
        "bayerndüsseldorf",
        "maccabi",
        "zalgiris",
        "virtus",
        "valencia basket",
    ]

    # ── Football — checked ONLY if basketball signals are absent ──────────────
    # Turkish top clubs (these are FOOTBALL unless overridden by basketball signal)
    _FOOTBALL_TURKISH_CLUBS = [
        "galatasaray", "fenerbahçe", "beşiktaş", "trabzonspor",
        "samsunspor", "kasımpaşa", "ankaragücü", "sivasspor",
        "konyaspor", "kayserispor", "adana demirspor", "başakşehir",
        "alanyaspor", "gaziantep", "hatayspor", "rizespor",
        "pendikspor", "antalyaspor", "giresunspor", "erzurumspor",
    ]
    # Major European football clubs (cover common GT match title formats)
    _FOOTBALL_EURO_CLUBS = [
        # England
        "arsenal", "chelsea", "liverpool", "manchester united", "manchester city",
        "tottenham", "newcastle", "west ham", "aston villa", "everton",
        "brighton", "brentford", "bournemouth", "fulham", "crystal palace",
        "nottingham", "wolves", "leicester", "southampton", "luton",
        # Spain
        "real madrid", "barcelona", "atletico", "sevilla", "valencia cf",
        "villarreal", "real sociedad", "athletic bilbao", "betis", "getafe",
        "celta", "girona", "las palmas", "rayo vallecano", "osasuna",
        # Germany
        "rb leipzig", "hoffenheim", "dortmund", "bayer leverkusen",
        "wolfsburg", "freiburg", "eintracht", "union berlin",
        "augsburg", "mainz", "bochum", "heidenheim",
        # Italy
        "juventus", "inter milan", "ac milan", "napoli", "roma",
        "lazio", "atalanta", "fiorentina", "bologna", "monza",
        "torino", "udinese", "cagliari", "lecce", "sassuolo",
        "genoa", "empoli", "frosinone", "verona", "salernitana",
        # France
        "psg", "lyon", "marseille", "monaco", "rennes", "lens",
        "nice", "strasbourg", "nantes", "montpellier", "reims",
        # Portugal / Netherlands / others
        "benfica", "porto", "sporting", "psv", "ajax", "feyenoord",
    ]
    # Football league / context keywords
    _FOOTBALL_CONTEXT = [
        "süper lig", "premier league", "la liga", "serie a", "bundesliga",
        "ligue 1", "champions league", "europa league", "conference league",
        "fa cup", "carabao", "copa del rey", "dfb pokal",
        "world cup", "euro 2024", "euro 2025", "euro 2026",
        "fifa", "uefa",
        "maçı", "derbi", "gol", "futbol",
        "fc ", " fc", "sc ", " sc", "afc", " afc",
        "united", "city", "rovers", "athletic",
    ]

    # ── Other sports ──────────────────────────────────────────────────────────
    _TENNIS_SIGNALS    = ["tennis", "wimbledon", "roland garros", "us open", "australian open", "atp", "wta", "set ", " set"]
    _MOTORSPORT_SIGNALS= ["formula 1", "f1", "motogp", "grand prix", "nascar", "rally"]
    _VOLLEYBALL_SIGNALS= ["voleybol", "volleyball", "cevzza"]
    _HANDBALL_SIGNALS  = ["hentbol", "handball", "ehf"]

    @classmethod
    def infer(cls, title: str, breakdown: Optional[str] = None) -> str:
        """
        Infer sport type from title and optional breakdown string.

        Args:
            title:     The trend title (e.g. 'fenerbahçe - olimpia milano')
            breakdown: Semicolon-delimited related queries (e.g. 'fb beko;euroleague')

        Returns:
            'football' | 'basketball' | 'tennis' | 'motorsport' |
            'volleyball' | 'handball' | 'unknown'
        """
        combined = title.lower()
        if breakdown:
            combined = combined + " " + breakdown.lower()

        # ── 1. Basketball — FIRST (captures fenerbahçe beko / euroleague) ──
        if any(sig in combined for sig in cls._BASKETBALL_DEFINITIVE):
            logger.debug(f"[sport_inferer] basketball detected in {title!r}")
            return "basketball"

        # ── 2. Tennis ──────────────────────────────────────────────────────
        if any(sig in combined for sig in cls._TENNIS_SIGNALS):
            return "tennis"

        # ── 3. Motorsport ──────────────────────────────────────────────────
        if any(sig in combined for sig in cls._MOTORSPORT_SIGNALS):
            return "motorsport"

        # ── 4. Volleyball ──────────────────────────────────────────────────
        if any(sig in combined for sig in cls._VOLLEYBALL_SIGNALS):
            return "volleyball"

        # ── 5. Handball ───────────────────────────────────────────────────
        if any(sig in combined for sig in cls._HANDBALL_SIGNALS):
            return "handball"

        # ── 6. Football — club name or context keyword match ───────────────
        title_low = title.lower()
        if any(club in title_low for club in cls._FOOTBALL_TURKISH_CLUBS):
            return "football"
        if any(club in title_low for club in cls._FOOTBALL_EURO_CLUBS):
            return "football"
        if any(ctx in combined for ctx in cls._FOOTBALL_CONTEXT):
            return "football"

        return "unknown"

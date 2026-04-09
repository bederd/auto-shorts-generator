"""
tools/run_live_pipeline.py
End-to-end pipeline: real CSV -> sports detection -> packet -> video function.
Writes output to data/logs/live_pipeline_run.txt (UTF-8, avoids PS pipe issues).

CANDIDATE SELECTION LOGIC:
  A scored ranking is used to pick the best upcoming football full_match.
  Score = sport_score + state_score + confidence + parse_score
  Candidates without football sport type are never fed to the video function.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LOG_DIR  = "data/logs"
LOG_FILE = os.path.join(LOG_DIR, "live_pipeline_run.txt")
os.makedirs(LOG_DIR, exist_ok=True)
log_fh = open(LOG_FILE, "w", encoding="utf-8")

def log(msg=""):
    log_fh.write(msg + "\n")
    log_fh.flush()

log("=" * 65)
log("  LIVE PIPELINE EXECUTION  (corrected classification pass)")
log("  Source: Google Trends TR, captured 2026-03-20 23:41")
log("=" * 65)

RUN_ID   = "run_live_demo_20260320_v2"
CSV_PATH = "data/raw/live_trends_TR_20260320_2341.csv"
LANGUAGE = "tr"

# ── STEP 1: Parse CSV ─────────────────────────────────────────────────────────
log()
log("[STEP 1] CSV Parsing")
from ingestion.trends.csv_parser import parse_csv_file
rows = parse_csv_file(CSV_PATH, country="TR")
log(f"  Parsed rows: {len(rows)}")
for i, r in enumerate(rows):
    log(f"  {i+1:>2}. [{r['volume'] or '?':>6}]  {r['title']}")

# ── STEP 2: Normalize ─────────────────────────────────────────────────────────
log()
log("[STEP 2] Normalization -> TrendItems")
from ingestion.trends.normalizer import TrendNormalizer
items = TrendNormalizer.normalize_list(rows, context_id=RUN_ID)
log(f"  Normalized: {len(items)} items")

# ── STEP 3: Detection + Classification ───────────────────────────────────────
log()
log("[STEP 3] Sports Detection + Classification (breakdown-aware)")
log(f"  {'Title':42s} det              sport      state")
log(f"  {'─'*42} {'─'*16} {'─'*10} {'─'*12}")

from sports.match_detector import MatchDetector
from sports.sport_type_inferer import SportTypeInferer
from sports.match_state import MatchState

candidates = []

for raw, item in zip(rows, items):
    bd         = raw.get("breakdown", "") or ""
    started_at = raw.get("start", None)

    det   = MatchDetector.detect(item)
    sport = SportTypeInferer.infer(item.title, breakdown=bd)
    state = MatchState.infer(item.title, breakdown=bd, started_at=started_at)

    log(f"  {item.title[:42]:42s} {det['detection_type']:16s} {sport:10s} {state}")

    if det["detection_type"] == "full_match":
        candidates.append({
            "raw":        raw,
            "item":       item,
            "det":        det,
            "sport":      sport,
            "state":      state,
            "breakdown":  bd,
            "started_at": started_at,
        })

# ── STEP 4: Candidate Scoring + Selection ─────────────────────────────────────
log()
log("[STEP 4] Candidate Scoring and Selection")
log(f"  {'Title':42s} sport      state        score")
log(f"  {'─'*42} {'─'*10} {'─'*12} {'─'*6}")

def score_candidate(c: dict) -> float:
    """
    Deterministic score for upcoming-football candidate ranking.
    Higher = better.
    """
    s = 0.0
    # Sport: football is required; basketball/unknown are penalised
    if c["sport"] == "football":
        s += 3.0
    elif c["sport"] in ("basketball",):
        s -= 5.0   # strong penalty — prevents misclassification from winning
    # State: upcoming is best, live is next (edge cases), finished/unknown bad
    if c["state"] == "upcoming":
        s += 2.0
    elif c["state"] == "live":
        s += 0.5
    elif c["state"] == "finished":
        s -= 3.0
    # Detection confidence
    s += c["det"]["confidence"]
    return s

scored = [(c, score_candidate(c)) for c in candidates]
scored.sort(key=lambda x: x[1], reverse=True)

for c, sc in scored:
    log(f"  {c['item'].title[:42]:42s} {c['sport']:10s} {c['state']:12s} {sc:+.2f}")

# Only consider positive-score candidates
football_pool = [(c, sc) for c, sc in scored if c["sport"] == "football" and sc > 0]

if not football_pool:
    log()
    log("  [WARN] No positive-score football full_match candidates found.")
    log("         Cannot feed ai_models_match_prediction_v1.")
    log_fh.close()
    print("Pipeline done (no valid football candidate). Check:", LOG_FILE)
    sys.exit(0)

selected, sel_score = football_pool[0]
log()
log(f"  SELECTED: {selected['item'].title!r}  (score={sel_score:+.2f})")
log(f"  This trend is being categorized as a football match candidate.")
log(f"  This trend is selected as the upcoming match test case.")
log(f"  Sport={selected['sport']}  State={selected['state']}  Conf={selected['det']['confidence']:.2f}")

# ── STEP 5: Normalized TrendItem ─────────────────────────────────────────────
log()
log("[STEP 5] Normalized TrendItem")
item = selected["item"]
log(f"  trend_id   : {item.trend_id}")
log(f"  title      : {item.title}")
log(f"  volume     : {item.volume_label}")
log(f"  country    : {item.country}")
log(f"  breakdown  : {selected['breakdown'][:80]}")

# ── STEP 6: Build SportsMatchPacket ──────────────────────────────────────────
log()
log("[STEP 6] SportsMatchPacket")
import hashlib
from sports.match_parser import MatchParser
from sports.simple_predictor import SimplePredictor
from sports.hooks_generator import HooksGenerator
from core.models.sports_match_packet import SportsMatchPacket

det    = selected["det"]
raw    = selected["raw"]
p_res  = MatchParser.parse_teams(item.title, det["detection_type"])

state  = selected["state"]
if state == "unknown":
    state = "upcoming"   # heuristic: match-format title trending = pre-match

prediction = SimplePredictor.predict(p_res["team_a"], p_res["team_b"],
                                     selected["sport"], det["detection_type"])
hooks      = HooksGenerator.generate(det["detection_type"], selected["sport"],
                                     p_res["team_a"], p_res["team_b"])
packet_id  = f"pkt_{hashlib.md5(item.trend_id.encode()).hexdigest()[:8]}"
quality    = "high" if p_res["parse_confidence"] >= 0.7 else "medium"

packet = SportsMatchPacket(
    packet_id       = packet_id,
    run_id          = RUN_ID,
    trend_id        = item.trend_id,
    source_title    = item.title,
    category        = "sports",
    sport_type      = selected["sport"],
    detection_type  = det["detection_type"],
    team_a          = p_res["team_a"],
    team_b          = p_res["team_b"],
    match_state     = state,
    confidence      = det["confidence"],
    parse_confidence= p_res["parse_confidence"],
    packet_quality  = quality,
    extracted_context={
        "reasons":      det["reasons"],
        "state_source": "breakdown_or_recency",
        "breakdown":    raw.get("breakdown", ""),
    },
    analysis={"parsed": bool(p_res["team_a"])},
    prediction=prediction,
    hooks=hooks,
)

log(f"  packet_id       : {packet.packet_id}")
log(f"  sport_type      : {packet.sport_type}")
log(f"  detection_type  : {packet.detection_type}")
log(f"  team_a          : {packet.team_a!r}")
log(f"  team_b          : {packet.team_b!r}")
log(f"  match_state     : {packet.match_state}")
log(f"  confidence      : {packet.confidence:.2f}")
log(f"  parse_confidence: {packet.parse_confidence:.2f}")
log(f"  packet_quality  : {packet.packet_quality}")
log(f"  hooks           : {packet.hooks}")

# ── STEP 7: Video Function Package ───────────────────────────────────────────
log()
log("[STEP 7] ai_models_match_prediction_v1")
from video_functions.ai_models_match_prediction.package_builder import PackageBuilder

vfp = PackageBuilder.build(packet, RUN_ID, language=LANGUAGE)
if vfp is None:
    log(f"  [FAIL] PackageBuilder returned None.")
    log(f"         Requires: sport=football, detection=full_match, state=upcoming")
    log(f"         Got     : sport={packet.sport_type}, detection={packet.detection_type}, state={packet.match_state}")
else:
    log()
    log("  --- 4 AI Prediction Packets ---")
    for p in vfp.ai_predictions:
        log(f"  [{p.label:10s}] {p.score_guess}  {p.winner_guess:24s} | {p.rationale_line}")
    log()
    log("  --- Script (6 segments) ---")
    for seg in vfp.script_segments:
        log(f"  [{seg['type']:20s}] {seg['text']}")
    log()
    log("  --- Package Metadata ---")
    for k, v in vfp.metadata.items():
        log(f"  {k}: {v}")

    # ── STEP 8: Save ──────────────────────────────────────────────────────
    log()
    log("[STEP 8] Saving")
    import json
    ART_DIR = f"data/processed/video_function_packages/{RUN_ID}"
    os.makedirs(ART_DIR, exist_ok=True)
    art_path = os.path.join(ART_DIR, f"ai_models_match_prediction_v1_{RUN_ID}.json")
    with open(art_path, "w", encoding="utf-8") as f:
        json.dump(vfp.model_dump(mode="json"), f, indent=2, ensure_ascii=False, default=str)
    log(f"  VideoFunctionPackage -> {art_path}")

log()
log("[DONE]")
log_fh.close()
print(f"Pipeline complete. Results in: {LOG_FILE}")

"""
run_trends_acquisition_mvp.py

Multi-source trend acquisition smoke test.
Priority: RSS (trending) → pytrends (explore) → manual CSV fallback.
Acquisition is GENERAL — no sport/football filter at this stage.
Classification happens AFTER collection.
"""
import sys, os, json, time
sys.path.insert(0, os.getcwd())

from ingestion.trends.provider_factory import fetch_with_fallback
from core.utils.logger import get_logger

logger = get_logger("acquisition_mvp")

SOURCES = ["trending", "explore_web", "explore_youtube"]
GEO     = "TR"
LIMIT   = 20   # top N from each source


def _classify_row(row: dict) -> str:
    """Quick post-parse classification label for display."""
    try:
        from sports.match_detector import MatchDetector
        from sports.sport_type_inferer import SportTypeInferer
        det   = MatchDetector.detect_title(row["title"])
        sport = SportTypeInferer.infer(row["title"], breakdown=row.get("breakdown", ""))
        det_t = det.get("detection_type", "none")
        if det_t == "none":
            return "non-sport"
        return f"{sport}:{det_t}"
    except Exception:
        return "?"


def run():
    run_id = f"mvp_{int(time.time())}"
    print(f"\n{'='*60}")
    print(f"  TREND ACQUISITION MVP  (run_id={run_id})")
    print(f"  geo={GEO}  limit={LIMIT}")
    print(f"{'='*60}\n")

    all_rows = []
    summary  = {}

    for src in SOURCES:
        print(f"--- {src.upper()} ---")
        result = fetch_with_fallback(source=src, geo=GEO, limit=LIMIT,
                                     allow_selenium=False, allow_manual=True)
        method = result["method"]
        count  = result["count"]
        error  = result["error"]

        if error:
            print(f"  [FAIL]  method={method!r}  error: {error}")
        else:
            print(f"  [OK]    method={method!r}  rows={count}")

        rows = result["rows"]
        for r in rows[:5]:
            vol   = r.get("volume") or r.get("score") or "-"
            label = _classify_row(r)
            breakdown_preview = ", ".join(r.get("breakdown_items", [])[:3]) or "-"
            print(f"    {vol:>8}  [{label:<22}]  {r['title']}")
            if breakdown_preview != "-":
                print(f"              breakdown: {breakdown_preview}")
        if count > 5:
            print(f"    ... and {count-5} more rows.")

        # tag all rows with source
        for r in rows:
            r["_run_id"] = run_id
        all_rows.extend(rows)

        summary[src] = {
            "method": method,
            "count":  count,
            "ok":     not bool(error),
        }
        print()

    # Save combined result
    out_dir = f"data/raw/acquisition_mvp/{run_id}"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "combined_trends.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"run_id": run_id, "summary": summary, "rows": all_rows},
                  f, indent=2, ensure_ascii=False)

    print(f"\n{'='*60}")
    print(f"  SUMMARY")
    print(f"{'='*60}")
    for src, info in summary.items():
        ok = "OK  " if info["ok"] else "FAIL"
        print(f"  {ok}  {src:<20}  method={info['method']:<10}  rows={info['count']}")
    print(f"\n  Total rows collected: {len(all_rows)}")
    print(f"  Saved to: {out_path}")
    print()

    # Post-collection analysis: sports candidates
    _print_sport_analysis(all_rows)


def _print_sport_analysis(rows):
    """
    After collecting general trends, classify which items are sports matches.
    This is Step 3 of the pipeline: GENERAL TRENDS FIRST, CLASSIFICATION SECOND.
    """
    print(f"{'='*60}")
    print(f"  POST-COLLECTION SPORT ANALYSIS")
    print(f"{'='*60}")
    try:
        from sports.match_detector import MatchDetector
        from sports.sport_type_inferer import SportTypeInferer
    except ImportError:
        print("  [WARN] sports modules not importable — skipping classification")
        return

    seen = set()
    matches = []

    for row in rows:
        title = row["title"]
        if title in seen:
            continue
        seen.add(title)

        det   = MatchDetector.detect_title(title)
        sport = SportTypeInferer.infer(title, breakdown=row.get("breakdown",""))
        det_t = det.get("detection_type", "none")

        if det_t in ("full_match", "possible_match"):
            matches.append({
                "title":  title,
                "sport":  sport,
                "det":    det_t,
                "source": row.get("source","?"),
                "vol":    row.get("volume") or row.get("score") or "-",
            })

    if not matches:
        print("  No sports match candidates found in collected trends.")
        return

    print(f"  Found {len(matches)} sports match candidates:\n")
    football = [m for m in matches if m["sport"] == "football"]
    bball    = [m for m in matches if m["sport"] == "basketball"]
    other    = [m for m in matches if m["sport"] not in ("football","basketball")]

    for group, label in [(football,"FOOTBALL"), (bball,"BASKETBALL"), (other,"OTHER SPORT")]:
        if group:
            print(f"  [{label}]")
            for m in group:
                print(f"    {m['vol']:>8}  {m['title']}  ({m['source']})")
    print()


if __name__ == "__main__":
    run()

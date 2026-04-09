#!/usr/bin/env python3
"""
tools/run_trends_export_smoke_test.py

Real-export smoke test: triggers the Google Trends CSV export flow,
parses the downloaded file, and identifies likely upcoming football candidates.

Usage:
  python tools/run_trends_export_smoke_test.py
  python tools/run_trends_export_smoke_test.py --headless false
  python tools/run_trends_export_smoke_test.py --run-id my_run_001 --limit 30
  python tools/run_trends_export_smoke_test.py --csv path/to/existing.csv   # CSV-only mode

In CSV-only mode no browser is launched.
In live mode (default) the browser export is triggered first.
"""

import sys
import os
import json
import argparse
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import load_config, MasterConfig, SeleniumConfig, AppConfig
from ingestion.trends.csv_parser import parse_csv_file
from ingestion.trends.normalizer import TrendNormalizer
from sports.match_detector import MatchDetector
from sports.sport_type_inferer import SportTypeInferer
from sports.match_state import MatchState
from core.utils.logger import get_logger

logger = get_logger("smoke_test")

# ── Simple football upcoming candidate heuristics ────────────────────────────

BREAKDOWN_UPCOMING_SIGNALS = [
    "önizleme", "muhtemel 11", "tahmin", "bahis", "hangi kanalda",
    "saat kaçta", "preview", "lineup", "squad",
]


def _looks_upcoming(raw_row: dict) -> bool:
    title = (raw_row.get("title") or "").lower()
    breakdown = (raw_row.get("breakdown") or "").lower()
    title_state = MatchState.infer(raw_row.get("title", ""))
    if title_state in ("finished", "live"):
        return False
    if title_state == "upcoming":
        return True
    # Breakdown heuristic
    return any(s in breakdown for s in BREAKDOWN_UPCOMING_SIGNALS)


def _is_likely_football_match(raw_row: dict, item) -> bool:
    from core.models.trend_item import TrendItem
    det = MatchDetector.detect(item)
    sport = SportTypeInferer.infer(item.title)
    return det["detection_type"] == "full_match" and sport == "football"


# ── Artifact saving ──────────────────────────────────────────────────────────

def _save(data: dict, run_id: str, label: str, out_dir: str) -> str:
    path = os.path.join(out_dir, "smoke_test_exports", run_id)
    os.makedirs(path, exist_ok=True)
    fname = f"{label}_{run_id}.json"
    fpath = os.path.join(path, fname)
    with open(fpath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)
    return fpath


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Google Trends export → football match candidate finder")
    parser.add_argument("--csv",       default=None,
                        help="Skip browser export and parse this CSV directly")
    parser.add_argument("--headless",  default="true", choices=["true", "false"])
    parser.add_argument("--run-id",    default=None)
    parser.add_argument("--limit",     type=int, default=50)
    parser.add_argument("--out-dir",   default="data/processed")
    parser.add_argument("--config",    default="configs/base.yaml")
    args = parser.parse_args()

    os.chdir(ROOT)
    run_id = args.run_id or f"smoke_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    cfg    = load_config(args.config)
    headless = args.headless.lower() == "true"

    print(f"\n[SMOKE TEST] run_id={run_id}")

    # ── Step 1: Acquire CSV ──────────────────────────────────────────────────
    csv_path = args.csv

    if csv_path:
        print(f"[Step 1] CSV-only mode. Using: {csv_path}")
    else:
        print(f"[Step 1] Launching browser export flow ...")
        # Override config with CLI headless flag
        cfg.selenium.enabled = True
        cfg.selenium.headless = headless
        cfg.selenium.strategy = "export_csv"

        from ingestion.trends.selenium_google_trends_provider import SeleniumGoogleTrendsProvider
        from ingestion.trends.selenium_driver_manager import SeleniumDriverManager

        dm = SeleniumDriverManager(cfg.selenium)
        try:
            from ingestion.trends.selenium_google_trends_provider import SeleniumGoogleTrendsProvider as P
            provider = P(cfg)

            # We need the raw CSV path after download; monkey-patch to capture it
            downloaded_path = [None]
            original_wait = dm.wait_for_download

            def _patched_wait(timeout_sec=30):
                result = original_wait(timeout_sec=timeout_sec)
                downloaded_path[0] = result
                return result

            dm.wait_for_download = _patched_wait

            raw_rows = provider.fetch_raw_trends(limit=args.limit)
            csv_path = downloaded_path[0]

            if not raw_rows:
                print("[ERROR] Export produced no rows. Run the diagnostic for details:")
                print("         python -m ingestion.trends.diagnostic --headless false")
                sys.exit(1)

        except Exception as e:
            print(f"[ERROR] Export flow failed: {e}")
            print("\nRun the diagnostic for step-by-step details:")
            print("  python -m ingestion.trends.diagnostic --headless false")
            sys.exit(1)

    # ── Step 2: Parse CSV ────────────────────────────────────────────────────
    print(f"\n[Step 2] Parsing CSV: {csv_path}")
    rows = parse_csv_file(csv_path, country=cfg.app.country)

    if not rows:
        print("[ERROR] CSV parsed to zero rows. Check the file manually.")
        sys.exit(1)

    print(f"         Parsed {len(rows)} rows.")

    # ── Step 3: Normalize ────────────────────────────────────────────────────
    print(f"\n[Step 3] Normalizing {len(rows)} rows → TrendItems ...")
    items = TrendNormalizer.normalize_list(rows, context_id=run_id)
    print(f"         Normalized items: {len(items)}")

    # ── Step 4: Print all trends ─────────────────────────────────────────────
    print(f"\n[Step 4] All parsed trends (top {min(len(items), 20)}):")
    print(f"  {'#':>3}  {'Volume':>8}  Title")
    print(f"  {'─'*3}  {'─'*8}  {'─'*45}")
    for i, item in enumerate(items[:20]):
        vol = (item.volume_label or "?").rjust(8)
        print(f"  {i+1:>3}  {vol}  {item.title}")

    # ── Step 5: Football match candidates ────────────────────────────────────
    print(f"\n[Step 5] Upcoming football full-match candidates:")
    candidates = []
    for raw, item in zip(rows, items):
        if _is_likely_football_match(raw, item) and _looks_upcoming(raw):
            candidates.append((raw, item))

    if not candidates:
        print("  (none found — may need breakdown inspection or --force-state upstream)")
    else:
        for raw, item in candidates:
            det = MatchDetector.detect(item)
            print(f"  → {item.title!r}  vol={item.volume_label}  conf={det['confidence']:.2f}")
            bd = raw.get("breakdown", "")
            if bd:
                print(f"    breakdown: {bd[:80]}")

    # ── Step 6: Save artifacts ───────────────────────────────────────────────
    print(f"\n[Step 6] Saving artifacts ...")
    raw_artifact = {
        "run_id":    run_id,
        "csv_path":  csv_path,
        "row_count": len(rows),
        "rows":      rows,
    }
    p1 = _save(raw_artifact, run_id, "raw_csv_rows", args.out_dir)
    print(f"  Raw rows  → {p1}")

    candidate_artifact = {
        "run_id":     run_id,
        "candidates": [
            {
                "title":       item.title,
                "volume":      item.volume_label,
                "breakdown":   raw.get("breakdown", ""),
                "trend_id":    item.trend_id,
            }
            for raw, item in candidates
        ]
    }
    p2 = _save(candidate_artifact, run_id, "football_candidates", args.out_dir)
    print(f"  Candidates → {p2}")

    print(f"\n[SMOKE TEST COMPLETE] run_id={run_id}")


if __name__ == "__main__":
    main()

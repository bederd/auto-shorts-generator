"""
diagnostic.py — Source-specific diagnostic tool for Google Trends acquisition.
Usage: python -m ingestion.trends.diagnostic --source trending --headless false
"""

import argparse
import sys, os
sys.path.insert(0, os.getcwd())

from app.config import load_config
from ingestion.trends.selenium_google_trends_provider import SeleniumGoogleTrendsProvider
from core.utils.logger import get_logger

logger = get_logger("diagnostic")

def run_diagnostic(source: str, headless: bool):
    print("\n" + "="*60)
    print(f" DIAGNOSTIC: {source.upper()} ACQUISITION")
    print("="*60)
    
    # Resolve absolute paths for config files
    base_dir = os.getcwd()
    base_yaml = os.path.join(base_dir, "configs", "base.yaml")
    local_yaml = os.path.join(base_dir, "configs", "local.yaml")
    
    config = load_config(base_path=base_yaml, local_path=local_yaml)
    config.selenium.enabled = True
    config.selenium.headless = headless
    
    provider = SeleniumGoogleTrendsProvider(config)
    
    print(f"\n[1] Starting acquisition for source: {source}...")
    try:
        rows = provider.fetch_raw_trends(limit=limit if "limit" in locals() else 10, source=source)
        print(f"\n[OK] Successfully parsed {len(rows)} rows.")
        
        if rows:
            print("\n[2] Top Parsed Rows & Analysis:")
            from sports.match_detector import MatchDetector
            from sports.sport_type_inferer import SportTypeInferer
            
            for i, row in enumerate(rows[:limit]):
                title = row['title']
                vol_val = row.get("volume") or row.get("score") or row.get("change_label") or "?"
                
                # Analyze
                det = MatchDetector.detect_title(title)
                sport = SportTypeInferer.infer(title, breakdown=row.get("breakdown", ""))
                
                match_label = f"[{det['detection_type']}]" if det['detection_type'] != "none" else ""
                sport_label = f"({sport})" if sport != "unknown" else ""
                
                print(f"  {i+1}. [{vol_val:>8}] {title}")
                if match_label or sport_label:
                    print(f"     -> {match_label} {sport_label}")
                if row.get("breakdown_items"):
                    print(f"     Breakdown: {row['breakdown_items']}")
        else:
            print("\n[WARN] Acquisition succeeded but CSV was empty.")
            
    except Exception as e:
        print(f"\n[FAIL] Diagnostic failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="trending", choices=["trending", "explore_web", "explore_youtube"])
    parser.add_argument("--headless", type=str, default="true")
    args = parser.parse_args()
    
    is_headless = args.headless.lower() == "true"
    run_diagnostic(args.source, is_headless)

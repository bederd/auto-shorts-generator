"""
manual_csv_loader.py

Explicit fallback mode: load trend data from hand-placed CSV files.

Usage:
  Place a Google Trends CSV export in:
    data/raw/manual/<geo>/<filename>.csv

  Then call:
    rows = load_manual_csv(geo="TR")

This is NOT pretend automation. It is an honest, clearly-labeled
fallback for when automated paths are unavailable.
"""
import os
import glob
from typing import List, Dict, Any, Optional

from ingestion.trends.csv_parser import parse_csv_file
from core.utils.logger import get_logger

logger = get_logger(__name__)

MANUAL_CSV_DIR = "data/raw/manual"


def load_manual_csv(
    geo: str = "TR",
    filename: Optional[str] = None,
    source_label: str = "manual_csv",
) -> List[Dict[str, Any]]:
    """
    Load a CSV previously exported from Google Trends and placed in the manual directory.

    If filename is not given, loads the most recently modified CSV in that geo directory.
    """
    geo_dir = os.path.join(MANUAL_CSV_DIR, geo.upper())
    os.makedirs(geo_dir, exist_ok=True)

    if filename:
        path = os.path.join(geo_dir, filename)
    else:
        # Find most recent CSV
        pattern = os.path.join(geo_dir, "*.csv")
        matches = sorted(glob.glob(pattern), key=os.path.getmtime, reverse=True)
        if not matches:
            logger.warning(f"[manual_loader] No CSV files found in {geo_dir}.")
            logger.warning(f"[manual_loader] Place a Google Trends CSV export in: {geo_dir}")
            return []
        path = matches[0]
        logger.info(f"[manual_loader] Using most recent file: {path}")

    if not os.path.exists(path):
        logger.error(f"[manual_loader] File not found: {path}")
        return []

    rows = parse_csv_file(path, country=geo, source=source_label)
    logger.info(f"[manual_loader] Loaded {len(rows)} rows from {path}")
    return rows


def list_manual_files(geo: str = "TR") -> List[str]:
    """Return a list of available manual CSV files for the given geo."""
    geo_dir = os.path.join(MANUAL_CSV_DIR, geo.upper())
    if not os.path.exists(geo_dir):
        return []
    return sorted(glob.glob(os.path.join(geo_dir, "*.csv")))

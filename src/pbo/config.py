"""Paths and configuration loading shared by every module."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "config"
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REFERENCE_DIR = DATA_DIR / "reference"
RESULTS_DIR = ROOT / "results"
DOCS_DIR = ROOT / "docs"

for _d in (RAW_DIR, PROCESSED_DIR, REFERENCE_DIR, RESULTS_DIR):
    _d.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=None)
def load(name: str) -> dict:
    """Load ``config/<name>.yaml``."""
    with open(CONFIG_DIR / f"{name}.yaml", encoding="utf8") as fh:
        return yaml.safe_load(fh)


def study_area() -> dict:
    return load("study_area")


PROJECTED_CRS = "EPSG:32618"
WGS84 = "EPSG:4326"

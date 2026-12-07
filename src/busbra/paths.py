"""Project-wide path resolution."""

from __future__ import annotations

import os
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
TABLES_DIR = PROJECT_ROOT / "reports" / "tables"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def data_root() -> Path:
    """BUS-BRA root folder (contains Images/, Masks/, bus_data.csv).

    Priority: BUSBRA_ROOT env var > configs/paths.yaml.
    """
    env = os.environ.get("BUSBRA_ROOT")
    if env:
        return Path(env)
    cfg = yaml.safe_load((PROJECT_ROOT / "configs" / "paths.yaml").read_text(encoding="utf-8"))
    return Path(cfg["data_root"])

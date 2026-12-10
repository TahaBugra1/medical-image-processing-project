"""Reproducible run setup, artifact writing, and fold-level aggregation."""

from __future__ import annotations

import json
import math
import random
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
from scipy import stats
import torch
import yaml

from busbra.paths import PROJECT_ROOT

OUTPUTS_DIR = PROJECT_ROOT / "outputs"


def set_seed(seed: int) -> None:
    """Seed Python, NumPy, and PyTorch for repeatable experiments."""
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or not 0 <= seed <= 2**32 - 1:
        raise ValueError("seed must be an integer between 0 and 2**32 - 1.")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def _git_state() -> tuple[str, bool]:
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    dirty = bool(
        subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=PROJECT_ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    )
    return commit, dirty


def _json_safe(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, np.ndarray):
        return _json_safe(value.tolist())
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        number = float(value)
        return number if math.isfinite(number) else None
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def create_run(
    experiment: str,
    fold: int,
    config: Mapping[str, Any],
    seed: int,
    *,
    output_root: Path = OUTPUTS_DIR,
) -> Path:
    """Create a uniquely named run directory and write its config/metadata."""
    if not experiment.strip():
        raise ValueError("experiment must not be empty.")
    if isinstance(fold, bool) or not isinstance(fold, (int, np.integer)) or fold < 1:
        raise ValueError("fold must be a positive integer.")
    set_seed(seed)
    commit, dirty = _git_state()
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", experiment.strip()).strip("._-")
    if not slug:
        raise ValueError("experiment must contain at least one letter or number.")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    run_dir = Path(output_root) / f"{timestamp}_{slug}_f{fold}"
    run_dir.mkdir(parents=True, exist_ok=False)

    (run_dir / "config.yaml").write_text(
        yaml.safe_dump(dict(config), sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    metadata = {
        "experiment": experiment,
        "fold": fold,
        "seed": seed,
        "git_commit": commit,
        "git_dirty": dirty,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "python": sys.version.split()[0],
        "torch": torch.__version__,
    }
    (run_dir / "run.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
    return run_dir


def save_run_results(
    run_dir: Path,
    metrics: Mapping[str, Any],
    predictions: pd.DataFrame | Sequence[Mapping[str, Any]],
) -> None:
    """Write metrics and image-level predictions into an initialized run."""
    run_dir = Path(run_dir)
    if not (run_dir / "run.json").is_file() or not (run_dir / "config.yaml").is_file():
        raise FileNotFoundError(f"{run_dir} is not an initialized experiment run.")
    prediction_frame = predictions if isinstance(predictions, pd.DataFrame) else pd.DataFrame(predictions)
    prediction_frame.to_csv(run_dir / "predictions.csv", index=False)
    # metrics.json is written last: its presence marks a fully finished fold.
    (run_dir / "metrics.json").write_text(
        json.dumps(_json_safe(metrics), indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )


def aggregate_fold_metrics(fold_metrics: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    """Mean, sample standard deviation, t-based 95% CI and valid-fold count per numeric metric.

    Text fields (e.g. ``gpu``, ``smp_version``) are run metadata, not metrics, and are skipped.
    """
    if not fold_metrics:
        raise ValueError("At least one fold metrics mapping is required.")
    metric_names = sorted({key for fold in fold_metrics for key in fold})
    rows = []
    for name in metric_names:
        present = [fold[name] for fold in fold_metrics if name in fold]
        if all(isinstance(value, str) for value in present):
            continue
        values = pd.to_numeric(
            pd.Series([fold.get(name, np.nan) for fold in fold_metrics]),
            errors="coerce",
        )
        values = values.replace([np.inf, -np.inf], np.nan).dropna()
        n = len(values)
        mean = float(values.mean()) if n else math.nan
        std = float(values.std(ddof=1)) if n > 1 else math.nan
        half_width = float(stats.t.ppf(0.975, n - 1)) * std / math.sqrt(n) if n > 1 else math.nan
        rows.append(
            {
                "metric": name,
                "mean": mean,
                "std": std,
                "ci95_low": mean - half_width,
                "ci95_high": mean + half_width,
                "n_folds": int(n),
            }
        )
    return pd.DataFrame(rows)

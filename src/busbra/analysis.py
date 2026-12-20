"""Load out-of-fold test predictions for T7 and line them up with the dataset metadata.

Every loader insists on the complete picture: five folds, each fold's file holding
exactly that fold's test images, every dataset image exactly once. A missing or
duplicated fold or image raises instead of silently shrinking the comparison.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from pathlib import Path

import pandas as pd

FOLDS = (1, 2, 3, 4, 5)
METADATA_COLUMNS = ("patient_id", "label", "fold5", "Device", "BIRADS")


def find_runs(outputs: Path, experiment: str) -> dict[int, Path]:
    """Finished runs ``<timestamp>_<experiment>_f<N>`` (metrics.json + predictions.csv), one per fold."""
    pattern = re.compile(rf"^[^_]+_{re.escape(experiment)}_f(\d+)$")
    runs: dict[int, Path] = {}
    for path in sorted(Path(outputs).iterdir()):
        match = pattern.match(path.name)
        if not match or not (path / "metrics.json").is_file() or not (path / "predictions.csv").is_file():
            continue
        fold = int(match.group(1))
        if fold in runs:
            raise ValueError(f"Two finished runs for {experiment} fold {fold}: {runs[fold].name}, {path.name}")
        runs[fold] = path
    if sorted(runs) != list(FOLDS):
        raise FileNotFoundError(f"{experiment}: expected folds {list(FOLDS)}, found {sorted(runs)} under {outputs}")
    return runs


def _combine(fold_files: Mapping[int, Path], metadata: pd.DataFrame, source: str) -> pd.DataFrame:
    truth = metadata.set_index("ID")
    parts = []
    for fold, path in sorted(fold_files.items()):
        frame = pd.read_csv(path)
        if not frame["ID"].isin(truth.index).all():
            raise ValueError(f"{source} fold {fold}: image IDs absent from the metadata.")
        if (truth.loc[frame["ID"], "fold5"].to_numpy() != fold).any():
            raise ValueError(f"{source} fold {fold}: file holds images of another test fold.")
        parts.append(frame.assign(fold=fold))
    combined = pd.concat(parts, ignore_index=True)
    if not combined["ID"].is_unique or set(combined["ID"]) != set(truth.index):
        raise ValueError(f"{source}: every dataset image must appear exactly once across the five folds.")
    matched = truth.loc[combined["ID"]]
    for column in ("patient_id", "label"):
        if column in combined and (combined[column].to_numpy() != matched[column].to_numpy()).any():
            raise ValueError(f"{source}: {column} disagrees with the metadata.")
    extra = {c: matched[c].to_numpy() for c in METADATA_COLUMNS if c != "fold5" and c in matched}
    return combined.drop(columns=[c for c in extra if c in combined]).assign(**extra)


def load_runs(outputs: Path, experiment: str, metadata: pd.DataFrame) -> pd.DataFrame:
    runs = find_runs(outputs, experiment)
    return _combine({fold: run / "predictions.csv" for fold, run in runs.items()}, metadata, experiment)


def load_fold_selected(outputs_dir: Path, selection: pd.DataFrame, metadata: pd.DataFrame) -> pd.DataFrame:
    """Predictions of the configuration chosen in each fold (``fold``, ``run_dir`` columns)."""
    folds = [int(f) for f in selection["fold"]]
    if sorted(folds) != list(FOLDS):
        raise ValueError(f"Selection must name one run per fold, got folds {sorted(folds)}.")
    files = {}
    for fold, run_dir in zip(folds, selection["run_dir"]):
        path = Path(outputs_dir) / str(run_dir) / "predictions.csv"
        if not path.is_file():
            raise FileNotFoundError(path)
        files[fold] = path
    return _combine(files, metadata, str(outputs_dir))


def pair(a: pd.DataFrame, b: pd.DataFrame, columns: Sequence[str]) -> pd.DataFrame:
    """Join two methods' per-image columns on ID (suffixes ``_a``/``_b``); ID sets must match."""
    if set(a["ID"]) != set(b["ID"]) or not a["ID"].is_unique or not b["ID"].is_unique:
        raise ValueError("Both methods must cover the same unique image IDs.")
    keep = [c for c in ("patient_id", "label", "fold", "Device", "BIRADS") if c in a]
    left = a[["ID", *keep, *columns]].rename(columns={c: f"{c}_a" for c in columns})
    right = b[["ID", *columns]].rename(columns={c: f"{c}_b" for c in columns})
    return left.merge(right, on="ID", validate="one_to_one")


def percentile_within_fold(frame: pd.DataFrame, score: str = "score", fold: str = "fold") -> pd.Series:
    """Each score's percentile rank inside its own fold (ties averaged); removes cross-fold scale shifts."""
    return frame.groupby(fold)[score].rank(method="average", pct=True)

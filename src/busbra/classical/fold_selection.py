"""Per-fold configuration selection for the classical feature-selection matrix.

Each outer test fold's validation set is carved from the other folds' test patients, so
picking one configuration by the mean validation AUC across folds would let fold j's test
labels influence fold j's choice. Here every fold picks the configuration with the best
validation AUC of *that fold only* and reports that configuration's test metrics.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from itertools import product
from math import isfinite
from pathlib import Path

import pandas as pd
import yaml

from busbra.experiment import aggregate_fold_metrics

CELL_COLUMNS = ("selection_method", "feature_count", "classifier")
_META_COLUMNS = (
    "experiment", "fold", *CELL_COLUMNS, "validation_auc", "run_dir",
)


def load_selection_runs(output_root: Path, feature_set: str) -> pd.DataFrame:
    """Read completed R2 matrix runs of one feature set into one row per (experiment, fold).

    Only runs named like the matrix (``r2_<feature_set>_<method>_k<count>_<model>``) are kept;
    other runs sharing the output root (e.g. ``classical_<feature_set>_<model>``) are skipped.
    """
    records: dict[tuple[str, int], dict] = {}
    for run_file in sorted(Path(output_root).glob("*/run.json")):
        run_dir = run_file.parent
        config_path = run_dir / "config.yaml"
        metrics_path = run_dir / "metrics.json"
        predictions_path = run_dir / "predictions.csv"
        if not all(p.is_file() and p.stat().st_size for p in (config_path, metrics_path, predictions_path)):
            continue
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        if config.get("feature_set") != feature_set:
            continue
        run = json.loads(run_file.read_text(encoding="utf-8"))
        method = config.get("selection_method") or "none"
        record = {
            **json.loads(metrics_path.read_text(encoding="utf-8")),
            "experiment": run["experiment"],
            "fold": int(run["fold"]),
            "selection_method": method,
            "feature_count": "all" if method == "none" else str(config["select_k"]),
            "classifier": config["model"],
            "validation_auc": config.get("validation_auc"),
            "run_dir": run_dir.name,
        }
        matrix_name = (
            f"r2_{feature_set}_{record['selection_method']}_k{record['feature_count']}_{record['classifier']}"
        )
        if record["experiment"] != matrix_name:
            continue
        key = (record["experiment"], record["fold"])
        if key in records:
            previous = records[key]
            if {k: v for k, v in previous.items() if k != "run_dir"} != {
                k: v for k, v in record.items() if k != "run_dir"
            }:
                raise ValueError(
                    f"Conflicting duplicate runs for {key[0]}, fold {key[1]}: "
                    f"{previous['run_dir']} vs {record['run_dir']}."
                )
            continue
        records[key] = record
    frame = pd.DataFrame(list(records.values()))
    if frame.empty:
        return frame
    metric_columns = [c for c in frame.columns if c not in _META_COLUMNS]
    frame = frame[[*_META_COLUMNS, *metric_columns]]
    return frame.sort_values(["fold", "experiment"]).reset_index(drop=True)


def matrix_cells(
    methods: Sequence[str], counts: Sequence[int | str], models: Sequence[str]
) -> set[tuple[str, str, str]]:
    """Expected (selection_method, feature_count, classifier) cells of the matrix."""
    cases = {
        ("none" if count == "all" and method != "lasso" else method, str(count))
        for method, count in product(methods, counts)
        if method != "none" or count == "all"
    }
    return {(method, count, model) for (method, count), model in product(cases, models)}


def _k_rank(count: str) -> tuple[int, int]:
    return (1, 0) if count == "all" else (0, int(count))


def select_per_fold(
    runs: pd.DataFrame,
    *,
    methods: Sequence[str],
    counts: Sequence[int | str],
    models: Sequence[str],
    folds: Sequence[int] = (1, 2, 3, 4, 5),
) -> pd.DataFrame:
    """Pick, per fold, the cell with the best validation AUC of that fold alone.

    Ties (after rounding to 10 decimals) go to the smaller k ("all" last), then to the
    earlier method in ``methods`` (no selection last), then to the earlier model.
    """
    expected = matrix_cells(methods, counts, models)
    method_order = [*methods, "none"]
    model_order = list(models)
    chosen = []
    for fold in folds:
        fold_runs = runs[runs["fold"] == fold] if len(runs) else runs
        if fold_runs.empty:
            raise ValueError(f"Fold {fold} has no runs.")
        cells = list(fold_runs[list(CELL_COLUMNS)].itertuples(index=False, name=None))
        found = set(cells)
        if found != expected or len(cells) != len(found):
            raise ValueError(
                f"Fold {fold} cells do not match the matrix: "
                f"missing={sorted(expected - found)}, extra={sorted(found - expected)}, "
                f"duplicated={len(cells) - len(found)}."
            )
        aucs = pd.to_numeric(fold_runs["validation_auc"], errors="coerce")
        if not all(isfinite(v) and 0 <= v <= 1 for v in aucs):
            raise ValueError(f"Fold {fold} requires a finite validation_auc in [0, 1] for every cell.")

        def key(row):
            return (
                -round(float(row.validation_auc), 10),
                _k_rank(row.feature_count),
                method_order.index(row.selection_method),
                model_order.index(row.classifier),
            )

        best = min(fold_runs.itertuples(index=False), key=key)
        chosen.append(fold_runs[fold_runs["run_dir"] == best.run_dir].iloc[0])
    return pd.DataFrame(chosen).reset_index(drop=True)


def apply_selection(selection: pd.DataFrame, runs: pd.DataFrame) -> pd.DataFrame:
    """Map a fold selection onto another set of runs (same fold, same cell)."""
    rows = []
    for chosen in selection.itertuples(index=False):
        mask = runs["fold"] == chosen.fold
        for column in CELL_COLUMNS:
            mask &= runs[column] == getattr(chosen, column)
        matches = runs[mask]
        if len(matches) != 1:
            cell = tuple(getattr(chosen, column) for column in CELL_COLUMNS)
            raise ValueError(f"Expected exactly one run for fold {chosen.fold}, cell {cell}; found {len(matches)}.")
        rows.append(matches.iloc[0])
    return pd.DataFrame(rows).sort_values("fold").reset_index(drop=True)


def summarize_selection(selected: pd.DataFrame) -> pd.DataFrame:
    """Aggregate the selected runs' metrics over folds."""
    metrics = selected.drop(columns=[c for c in _META_COLUMNS if c in selected.columns])
    return aggregate_fold_metrics(metrics.to_dict(orient="records"))

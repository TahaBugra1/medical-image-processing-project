"""Create comparison and selection-stability tables from completed R2 runs."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from math import isfinite
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from busbra.experiment import OUTPUTS_DIR, aggregate_fold_metrics
from busbra.paths import TABLES_DIR


def summarize_feature_selection(
    output_root: Path = OUTPUTS_DIR,
    table_root: Path = TABLES_DIR,
    *,
    validation_only: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aggregate unique R2 runs into performance and stability tables."""
    experiments: dict[str, dict[int, dict[str, Any]]] = defaultdict(dict)

    for run_file in sorted(Path(output_root).glob("*/run.json")):
        run = json.loads(run_file.read_text(encoding="utf-8"))
        experiment = run["experiment"]
        if not experiment.startswith("r2_"):
            continue
        folds = experiments[experiment]
        config_path = run_file.parent / "config.yaml"
        metrics_path = run_file.parent / "metrics.json"
        predictions_path = run_file.with_name("predictions.csv")
        if not all(path.is_file() and path.stat().st_size for path in (config_path, metrics_path, predictions_path)):
            continue
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        method = config.get("selection_method") or "none"
        identity = {
            "selection_method": method,
            "feature_count": "all" if method == "none" else str(config["select_k"]),
            "classifier": config["model"],
        }
        if "feature_set" in config:
            identity.update(experiment=experiment, feature_set=config["feature_set"],
                            feature_sha256=config["feature_sha256"])
        fold = int(run["fold"])
        record = {
            "identity": identity,
            "metrics": json.loads(metrics_path.read_text(encoding="utf-8")),
            "selected_features": config.get("selected_features", []),
            "feature_columns": config["feature_columns"],
            "validation_auc": config.get("validation_auc"),
        }
        if fold in folds:
            if folds[fold] != record:
                raise ValueError(f"Conflicting duplicate R2 runs for {experiment}, fold {fold}.")
            continue
        folds[fold] = record

    if not experiments:
        raise FileNotFoundError(f"No R2 run results found under {output_root}.")

    comparison_rows = []
    stability_rows = []
    validation_rows = []
    for experiment, fold_records in sorted(experiments.items()):
        if set(fold_records) != set(range(1, 6)):
            raise ValueError(f"{experiment} requires completed folds 1-5; found {sorted(fold_records)}.")
        identity = fold_records[1]["identity"]
        if any(record["identity"] != identity for record in fold_records.values()):
            raise ValueError(f"{experiment} has inconsistent feature provenance or configuration across folds.")
        validation = [record["validation_auc"] for _, record in sorted(fold_records.items())]
        if validation_only or any(value is not None for value in validation) or "feature_set" in identity:
            if not all(value is not None and isfinite(value) and 0 <= value <= 1 for value in validation):
                raise ValueError(f"{experiment} requires a finite validation_auc for each of its five folds.")
            validation_rows.append({
                **identity, "validation_auc_mean": np.mean(validation),
                "validation_auc_std": np.std(validation, ddof=1), "n_folds": len(validation),
            })
        fold_metrics = [record["metrics"] for _, record in sorted(fold_records.items())]
        summary = aggregate_fold_metrics(fold_metrics)
        for row in summary.to_dict(orient="records"):
            comparison_rows.append({**identity, **row})

        selected_by_feature = defaultdict(set)
        feature_universe = set()
        for fold, record in fold_records.items():
            feature_universe.update(record["feature_columns"])
            for feature in set(record["selected_features"]):
                selected_by_feature[feature].add(fold)
        n_folds = len(fold_records)
        for feature in sorted(feature_universe):
            selected_folds = sorted(selected_by_feature[feature])
            stability_rows.append(
                {
                    **identity,
                    "feature": feature,
                    "selection_basis": (
                        "top_mean_absolute_pca_loading"
                        if identity["selection_method"] == "pca"
                        else "no_selection"
                        if identity["selection_method"] == "none"
                        else "selector_support"
                    ),
                    "selected_folds": len(selected_folds),
                    "selection_rate": len(selected_folds) / n_folds,
                    "n_folds": n_folds,
                }
            )

    comparison = pd.DataFrame(comparison_rows)
    stability = pd.DataFrame(stability_rows)
    table_root = Path(table_root)
    table_root.mkdir(parents=True, exist_ok=True)
    if not validation_only:
        comparison.to_csv(table_root / "feature_selection_comparison.csv", index=False)
        stability.to_csv(table_root / "feature_selection_stability.csv", index=False)
    if validation_rows:
        ranking = pd.DataFrame(validation_rows).sort_values(
            ["validation_auc_mean", "selection_method", "feature_count", "classifier"],
            ascending=[False, True, True, True],
        )
        ranking.to_csv(table_root / "feature_selection_validation_ranking.csv", index=False)
    return comparison, stability


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--tables", type=Path, default=TABLES_DIR)
    parser.add_argument("--validation-only", action="store_true")
    args = parser.parse_args()
    comparison, stability = summarize_feature_selection(
        args.outputs, args.tables, validation_only=args.validation_only
    )
    if args.validation_only:
        print(f"Validation ranking -> {args.tables / 'feature_selection_validation_ranking.csv'}")
    else:
        print(f"Comparison: {len(comparison)} rows; stability: {len(stability)} rows -> {args.tables}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

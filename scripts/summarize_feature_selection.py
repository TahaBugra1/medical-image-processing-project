"""Create comparison and selection-stability tables from completed R2 runs."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from busbra.experiment import OUTPUTS_DIR, aggregate_fold_metrics
from busbra.paths import TABLES_DIR


def summarize_feature_selection(
    output_root: Path = OUTPUTS_DIR,
    table_root: Path = TABLES_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aggregate unique R2 runs into performance and stability tables."""
    experiments: dict[tuple[str, str, str], dict[int, dict[str, Any]]] = defaultdict(dict)
    feature_universe: dict[tuple[str, str, str], set[str]] = defaultdict(set)

    for run_file in sorted(Path(output_root).glob("*/run.json")):
        run = json.loads(run_file.read_text(encoding="utf-8"))
        if not run["experiment"].startswith("r2_"):
            continue
        config_path = run_file.parent / "config.yaml"
        metrics_path = run_file.parent / "metrics.json"
        if not config_path.is_file() or not metrics_path.is_file():
            raise FileNotFoundError(f"Incomplete R2 run: {run_file.parent}")
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        method = config.get("selection_method")
        count = str(config.get("select_k"))
        model = config["model"]
        key = (method, count, model)
        fold = int(run["fold"])
        record = {
            "metrics": json.loads(metrics_path.read_text(encoding="utf-8")),
            "selected_features": config.get("selected_features", []),
            "feature_columns": config["feature_columns"],
        }
        feature_universe[key].update(record["feature_columns"])
        if fold in experiments[key]:
            if experiments[key][fold] != record:
                raise ValueError(
                    f"Conflicting duplicate R2 runs for method={method}, k={count}, "
                    f"model={model}, fold={fold}."
                )
            continue
        experiments[key][fold] = record

    if not experiments:
        raise FileNotFoundError(f"No R2 run results found under {output_root}.")

    comparison_rows = []
    stability_rows = []
    for key, fold_records in sorted(experiments.items()):
        method, count, model = key
        fold_metrics = [record["metrics"] for _, record in sorted(fold_records.items())]
        summary = aggregate_fold_metrics(fold_metrics)
        for row in summary.to_dict(orient="records"):
            comparison_rows.append(
                {
                    "selection_method": method,
                    "feature_count": count,
                    "classifier": model,
                    **row,
                }
            )

        selected_by_feature = defaultdict(set)
        for fold, record in fold_records.items():
            for feature in set(record["selected_features"]):
                selected_by_feature[feature].add(fold)
        n_folds = len(fold_records)
        for feature in sorted(feature_universe[key]):
            selected_folds = sorted(selected_by_feature[feature])
            stability_rows.append(
                {
                    "selection_method": method,
                    "feature_count": count,
                    "classifier": model,
                    "feature": feature,
                    "selection_basis": (
                        "top_mean_absolute_pca_loading"
                        if method == "pca"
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
    comparison.to_csv(table_root / "feature_selection_comparison.csv", index=False)
    stability.to_csv(table_root / "feature_selection_stability.csv", index=False)
    return comparison, stability


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--tables", type=Path, default=TABLES_DIR)
    args = parser.parse_args()
    comparison, stability = summarize_feature_selection(args.outputs, args.tables)
    print(
        f"Comparison: {len(comparison)} rows; stability: {len(stability)} rows "
        f"-> {args.tables}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

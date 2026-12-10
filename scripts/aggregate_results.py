"""Aggregate completed fold runs into a CSV summary.

Usage:
    python scripts/aggregate_results.py
    python scripts/aggregate_results.py --outputs outputs --out reports/tables/metrics.csv
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import pandas as pd

from busbra.experiment import OUTPUTS_DIR, aggregate_fold_metrics
from busbra.paths import TABLES_DIR


def aggregate_runs(output_root: Path, output_file: Path) -> pd.DataFrame:
    grouped: dict[str, list[tuple[int, dict]]] = defaultdict(list)
    for run_file in sorted(Path(output_root).glob("*/run.json")):
        metrics_file = run_file.parent / "metrics.json"
        if not metrics_file.is_file():
            continue
        run = json.loads(run_file.read_text(encoding="utf-8"))
        if run["experiment"].endswith("_trial"):
            continue  # trial runs are validation-only and never belong in the results table
        metrics = json.loads(metrics_file.read_text(encoding="utf-8"))
        grouped[run["experiment"]].append((int(run["fold"]), metrics))

    if not grouped:
        raise FileNotFoundError(f"No completed experiment runs found under {output_root}.")

    tables = []
    for experiment, runs in sorted(grouped.items()):
        folds = [fold for fold, _ in runs]
        if len(folds) != len(set(folds)):
            raise ValueError(f"Experiment {experiment!r} has multiple runs for the same fold.")
        summary = aggregate_fold_metrics([metrics for _, metrics in runs])
        summary.insert(0, "experiment", experiment)
        tables.append(summary)
    result = pd.concat(tables, ignore_index=True)
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_file, index=False)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--out", type=Path, default=TABLES_DIR / "aggregated_metrics.csv")
    args = parser.parse_args()
    result = aggregate_runs(args.outputs, args.out)
    print(f"Aggregated {result['experiment'].nunique()} experiment(s) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

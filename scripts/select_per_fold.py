"""Choose a configuration per fold by that fold's own validation AUC.

Selection mode:  --config configs/feature_selection.yaml
Apply mode:      --selection <fold_selection.csv> (reuse a selection on another run set)
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from busbra.classical.fold_selection import (
    CELL_COLUMNS,
    apply_selection,
    load_selection_runs,
    select_per_fold,
    summarize_selection,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs", type=Path, required=True)
    parser.add_argument("--feature-set", required=True)
    parser.add_argument("--tables", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--config", type=Path, help="Selection config (methods, feature_counts, models, folds).")
    mode.add_argument("--selection", type=Path, help="Existing fold_selection.csv to apply.")
    args = parser.parse_args(argv)

    runs = load_selection_runs(args.outputs, args.feature_set)
    if args.config is not None:
        config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
        selected = select_per_fold(
            runs,
            methods=config["methods"],
            counts=config["feature_counts"],
            models=config["models"],
            folds=config["folds"],
        )
    else:
        selection = pd.read_csv(args.selection, dtype={column: str for column in CELL_COLUMNS})
        selected = apply_selection(selection, runs)

    summary = summarize_selection(selected)
    args.tables.mkdir(parents=True, exist_ok=True)
    selected.to_csv(args.tables / "fold_selection.csv", index=False)
    summary.to_csv(args.tables / "fold_selection_summary.csv", index=False)
    auc = summary[summary["metric"] == "auc"].iloc[0]
    print(f"AUC {auc['mean']:.4f} +/- {auc['std']:.4f} over {int(auc['n_folds'])} folds -> {args.tables}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

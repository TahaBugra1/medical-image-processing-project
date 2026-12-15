"""Re-fit each fold's expert-selected configuration on a predicted-mask feature table.

Fold j uses the configuration chosen from the expert runs by fold j's own validation AUC,
then runs it once on --features (the predicted-mask table) via run_selection_matrix.py.
The selection stays in memory; nothing is written into the working tree.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import pandas as pd
import yaml

from busbra.classical.fold_selection import load_selection_runs, select_per_fold
from busbra.paths import PROJECT_ROOT


def pred_run_commands(
    selection: pd.DataFrame,
    *,
    config: Path,
    classical_config: Path,
    features: Path,
    output_root: Path,
) -> list[list[str]]:
    """One run_selection_matrix.py command per selected fold."""
    script = PROJECT_ROOT / "scripts" / "run_selection_matrix.py"
    return [
        [
            sys.executable, str(script),
            "--config", str(config),
            "--classical-config", str(classical_config),
            "--method", str(row.selection_method),
            "--k", str(row.feature_count),
            "--model", str(row.classifier),
            "--fold", str(int(row.fold)),
            "--features", str(features),
            "--output-root", str(output_root),
        ]
        for row in selection.itertuples(index=False)
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expert-outputs", type=Path, default=PROJECT_ROOT / "outputs" / "t5_cnn_expert")
    parser.add_argument("--feature-set", default="cnn_r50in1k_expert")
    parser.add_argument("--config", type=Path, default=PROJECT_ROOT / "configs" / "feature_selection_cnn.yaml")
    parser.add_argument("--classical-config", type=Path, default=PROJECT_ROOT / "configs" / "classical.yaml")
    parser.add_argument("--features", type=Path, required=True, help="Predicted-mask Parquet feature table.")
    parser.add_argument("--output-root", type=Path, default=PROJECT_ROOT / "outputs" / "t5_cnn_pred")
    args = parser.parse_args(argv)
    if not args.features.is_file():
        parser.error(f"--features must point to an existing Parquet file: {args.features}")

    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    runs = load_selection_runs(args.expert_outputs, args.feature_set)
    selection = select_per_fold(
        runs,
        methods=config["methods"],
        counts=config["feature_counts"],
        models=config["models"],
        folds=config["folds"],
    )
    commands = pred_run_commands(
        selection,
        config=args.config,
        classical_config=args.classical_config,
        features=args.features,
        output_root=args.output_root,
    )
    for command in commands:
        subprocess.run(command, check=True, cwd=PROJECT_ROOT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

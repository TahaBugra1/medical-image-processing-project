"""Run one nested, patient-aware classical classification fold.

Usage:
    python scripts/run_classical.py --model logistic_regression --fold 1
"""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from busbra.classical.features import load_classical_features
from busbra.classical.runner import run_classical_fold
from busbra.data.meta import load_metadata
from busbra.experiment import OUTPUTS_DIR
from busbra.paths import PROJECT_ROOT, data_root


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=PROJECT_ROOT / "configs" / "classical.yaml")
    parser.add_argument("--model")
    parser.add_argument("--fold", type=int)
    parser.add_argument("--features", type=Path, help="Path to an existing Parquet feature table.")
    parser.add_argument("--output-root", type=Path)
    args = parser.parse_args()
    if args.features is not None and not args.features.is_file():
        parser.error(f"--features must point to an existing Parquet file: {args.features}")

    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    model_name = args.model or "logistic_regression"
    if model_name not in config["models"]:
        raise ValueError(f"Model {model_name!r} is not defined in {args.config}.")
    fold = args.fold if args.fold is not None else int(config["fold"])
    root = data_root()
    metadata = load_metadata(root)

    feature_table, feature_source = load_classical_features(config["features"], args.features, root, metadata)

    model_config = config["models"][model_name]
    result = run_classical_fold(
        feature_table,
        metadata,
        fold=fold,
        model_name=model_name,
        estimator_options=model_config.get("options", {}),
        param_grid=model_config.get("grid", {}),
        seed=int(config["seed"]),
        val_fraction=float(config["val_fraction"]),
        inner_splits=int(config["inner_splits"]),
        select_k=config.get("select_k"),
        n_jobs=int(config["n_jobs"]),
        output_root=args.output_root or OUTPUTS_DIR,
        feature_source=feature_source,
    )
    print(f"fold={fold} model={model_name} threshold={result['threshold']:.6g}")
    print(f"best_params={result['best_params']}")
    print(f"metrics={result['metrics']}")
    print(f"run_dir={result['run_dir']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

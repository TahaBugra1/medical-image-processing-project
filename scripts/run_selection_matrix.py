"""Run fold-safe feature-selection experiments.

Run a small slice first:
    python scripts/run_selection_matrix.py --method anova --k 5 --model logistic_regression --fold 1
Run the configured matrix by omitting the filters.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from busbra.data.meta import load_metadata
from busbra.eda import compute_lesion_stats
from busbra.experiment import OUTPUTS_DIR
from busbra.classical.runner import run_classical_fold
from busbra.paths import PROJECT_ROOT, data_root


def _parse_feature_count(value: str) -> int | str:
    if value.lower() == "all":
        return "all"
    try:
        count = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Feature count must be an integer or 'all'.") from exc
    if count < 1:
        raise argparse.ArgumentTypeError("Feature count must be positive.")
    return count


def _selected(values: list | None, defaults: list, name: str) -> list:
    selection = values if values is not None else defaults
    unknown = set(selection) - set(defaults)
    if unknown:
        raise ValueError(f"Unknown {name}: {sorted(unknown)}.")
    return selection


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=PROJECT_ROOT / "configs" / "feature_selection.yaml",
    )
    parser.add_argument(
        "--classical-config",
        type=Path,
        default=PROJECT_ROOT / "configs" / "classical.yaml",
    )
    parser.add_argument("--method", action="append")
    parser.add_argument("--k", action="append", type=_parse_feature_count)
    parser.add_argument("--model", action="append")
    parser.add_argument("--fold", action="append", type=int)
    parser.add_argument("--features", type=Path, help="Path to an existing Parquet feature table.")
    parser.add_argument("--output-root", type=Path, default=OUTPUTS_DIR)
    args = parser.parse_args()
    if args.features is not None and not args.features.is_file():
        parser.error(f"--features must point to an existing Parquet file: {args.features}")

    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    classical_config = yaml.safe_load(args.classical_config.read_text(encoding="utf-8"))
    methods = _selected(args.method, config["methods"], "selection methods")
    counts = _selected(args.k, config["feature_counts"], "feature counts")
    models = _selected(args.model, config["models"], "models")
    folds = _selected(args.fold, config["folds"], "folds")
    unknown_models = set(models) - set(classical_config["models"])
    if unknown_models:
        raise ValueError(f"Models are not configured in {args.classical_config}: {sorted(unknown_models)}.")

    root = data_root()
    metadata = load_metadata(root)
    feature_path = args.features
    if feature_path is None:
        feature_path = Path(config["features"])
        if not feature_path.is_absolute():
            feature_path = PROJECT_ROOT / feature_path
    if args.features is not None or feature_path.is_file():
        feature_table = pd.read_parquet(feature_path)
    else:
        feature_table = compute_lesion_stats(root, metadata, cache=feature_path)

    for method in methods:
        for count in counts:
            count_label = str(count)
            for model_name in models:
                model_config = classical_config["models"][model_name]
                estimator_options = dict(model_config.get("options", {}))
                if model_name != "knn":
                    estimator_options.setdefault("random_state", int(config["seed"]))
                experiment = f"r2_{method}_k{count_label}_{model_name}"
                for fold in folds:
                    print(
                        f"Running {experiment}, fold {fold}...",
                        flush=True,
                    )
                    result = run_classical_fold(
                        feature_table,
                        metadata,
                        fold=fold,
                        model_name=model_name,
                        estimator_options=estimator_options,
                        param_grid=model_config.get("grid", {}),
                        seed=int(config["seed"]),
                        val_fraction=float(config["val_fraction"]),
                        inner_splits=int(config["inner_splits"]),
                        select_k=count,
                        selection_method=method,
                        selection_options=config.get("selector_options", {}).get(method, {}),
                        experiment_name=experiment,
                        n_jobs=int(config["n_jobs"]),
                        output_root=args.output_root,
                        pipeline_cache=args.output_root / ".pipeline_cache",
                    )
                    print(
                        f"Completed {experiment}, fold {fold}: "
                        f"AUC={result['metrics']['auc']:.4f}, "
                        f"run_dir={result['run_dir']}",
                        flush=True,
                    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

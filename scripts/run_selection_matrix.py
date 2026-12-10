"""Run fold-safe feature-selection experiments.

Run a small slice first:
    python scripts/run_selection_matrix.py --method anova --k 5 --model logistic_regression --fold 1
Run the configured matrix by omitting the filters.
"""

from __future__ import annotations

import argparse
import json
from itertools import product
from pathlib import Path

import yaml

from busbra.classical.features import load_classical_features
from busbra.classical.runner import run_classical_fold, seeded_options
from busbra.data.meta import load_metadata
from busbra.experiment import OUTPUTS_DIR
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
        raise ValueError(f"Unknown {name}: {sorted(unknown, key=str)}.")
    return list(dict.fromkeys(selection))


def selection_cases(methods: list[str], counts: list[int | str]) -> list[tuple[str, int | str]]:
    cases = (
        ("none" if count == "all" and method != "lasso" else method, count)
        for method, count in product(methods, counts)
        if method != "none" or count == "all"
    )
    return list(dict.fromkeys(cases))


def completed_cells(
    output_root: Path, expected: dict[str, dict], folds: list[int]
) -> set[tuple[str, int]]:
    completed = set()
    for manifest in output_root.glob("*/run.json"):
        run = json.loads(manifest.read_text(encoding="utf-8"))
        experiment, fold = run["experiment"], int(run["fold"])
        if experiment not in expected or fold not in folds:
            continue
        paths = [manifest.with_name(name) for name in ("config.yaml", "metrics.json", "predictions.csv")]
        if not all(path.is_file() and path.stat().st_size for path in paths):
            continue
        config = yaml.safe_load(paths[0].read_text(encoding="utf-8"))
        mismatches = [key for key, value in expected[experiment].items() if config.get(key) != value]
        if mismatches:
            raise ValueError(
                f"Existing {experiment}, fold {fold} differs in {', '.join(mismatches)}. "
                "Choose a different --output-root."
            )
        completed.add((experiment, fold))
    return completed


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
    methods = _selected(args.method, [*config["methods"], "none"], "selection methods") if args.method else config["methods"]
    counts = _selected(args.k, config["feature_counts"], "feature counts")
    models = _selected(args.model, config["models"], "models")
    folds = _selected(args.fold, config["folds"], "folds")
    unknown_models = set(models) - set(classical_config["models"])
    if unknown_models:
        raise ValueError(f"Models are not configured in {args.classical_config}: {sorted(unknown_models)}.")

    root = data_root()
    metadata = load_metadata(root)
    feature_table, source = load_classical_features(config["features"], args.features, root, metadata)
    settings = {
        "seed": int(config["seed"]), "val_fraction": float(config["val_fraction"]),
        "inner_splits": int(config["inner_splits"]),
    }
    cases = selection_cases(methods, counts)
    if not cases:
        parser.error("No selection runs match these filters. Method 'none' requires --k all.")
    expected = {}
    for (method, count), model in product(cases, models):
        model_config = classical_config["models"][model]
        experiment = f"r2_{source.feature_set}_{method}_k{count}_{model}"
        expected[experiment] = {
            **settings,
            "feature_set": source.feature_set,
            "feature_sha256": source.feature_sha256,
            "model": model,
            "selection_method": None if method == "none" else method,
            "select_k": None if method == "none" else count,
            "selection_options": config.get("selector_options", {}).get(method, {}),
            "estimator_options": seeded_options(model, model_config.get("options", {}), settings["seed"]),
            "parameter_grid": model_config.get("grid", {}),
        }
    completed = completed_cells(args.output_root, expected, folds)
    for experiment, options in expected.items():
        for fold in folds:
            if (experiment, fold) in completed:
                print(f"Skipping completed {experiment}, fold {fold}.", flush=True)
                continue
            print(f"Running {experiment}, fold {fold}...", flush=True)
            result = run_classical_fold(
                feature_table, metadata,
                fold=fold,
                model_name=options["model"],
                estimator_options=options["estimator_options"],
                param_grid=options["parameter_grid"],
                **settings,
                select_k=options["select_k"],
                selection_method=options["selection_method"],
                selection_options=options["selection_options"],
                experiment_name=experiment,
                n_jobs=int(config["n_jobs"]),
                output_root=args.output_root,
                feature_source=source,
            )
            print(
                f"Completed {experiment}, fold {fold}: "
                f"AUC={result['metrics']['auc']:.4f}, run_dir={result['run_dir']}",
                flush=True,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

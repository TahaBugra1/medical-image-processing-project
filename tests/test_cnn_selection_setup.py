"""CNN selection config, fractional RFE step and the predicted-mask run driver."""

from __future__ import annotations

import importlib.util
import sys

import numpy as np
import pandas as pd
import pytest
import yaml

from busbra.classical.fold_selection import matrix_cells
from busbra.classical.selection import build_selector
from busbra.paths import PROJECT_ROOT

CONFIGS = PROJECT_ROOT / "configs"


def _yaml(name: str) -> dict:
    return yaml.safe_load((CONFIGS / name).read_text(encoding="utf-8"))


def _load_driver():
    path = PROJECT_ROOT / "scripts" / "run_pred_selected.py"
    spec = importlib.util.spec_from_file_location("run_pred_selected", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_cnn_selection_config_differs_only_where_designed():
    base = _yaml("feature_selection.yaml")
    cnn = _yaml("feature_selection_cnn.yaml")

    def stripped(config: dict) -> dict:
        config = {key: value for key, value in config.items() if key not in ("features", "n_jobs")}
        options = {name: dict(value) for name, value in config["selector_options"].items()}
        options["rfe"].pop("step")
        return {**config, "selector_options": options}

    assert stripped(base) == stripped(cnn)
    assert cnn["features"] == "data/processed/features/cnn_r50in1k_expert.parquet"
    assert cnn["n_jobs"] == 8
    assert cnn["selector_options"]["rfe"]["step"] == 0.1
    assert cnn["selector_options"]["mrmr"]["n_jobs"] == 1
    assert cnn["selector_options"]["rf_importance"]["n_jobs"] == 1
    models = _yaml("classical.yaml")["models"]
    assert models["random_forest"]["options"]["n_jobs"] == 1
    assert models["xgboost"]["options"]["n_jobs"] == 1


def test_rfe_fractional_step_on_wide_table():
    rng = np.random.default_rng(0)
    y = np.repeat([0, 1], 30)
    X = rng.normal(size=(60, 300))
    X[:, 0] += 3 * y
    selector = build_selector("rfe", 5, options={"step": 0.1, "C": 1.0, "max_iter": 2000})
    assert selector.fit_transform(X, y).shape == (60, 5)


def test_pred_run_commands(tmp_path):
    driver = _load_driver()
    selection = pd.DataFrame(
        {
            "fold": [1, 2, 3],
            "selection_method": ["none", "lasso", "mrmr"],
            "feature_count": ["all", "all", "5"],
            "classifier": ["knn", "svm", "xgboost"],
        }
    )
    config, classical = tmp_path / "sel.yaml", tmp_path / "classical.yaml"
    features, output_root = tmp_path / "pred.parquet", tmp_path / "out"
    commands = driver.pred_run_commands(
        selection, config=config, classical_config=classical, features=features, output_root=output_root
    )
    assert len(commands) == 3
    script = str(PROJECT_ROOT / "scripts" / "run_selection_matrix.py")
    for command in commands:
        assert command[:2] == [sys.executable, script]
        assert command[command.index("--config") + 1] == str(config)
        assert command[command.index("--classical-config") + 1] == str(classical)
        assert command[command.index("--features") + 1] == str(features)
        assert command[command.index("--output-root") + 1] == str(output_root)
    first, second, third = commands
    assert ["--method", "none", "--k", "all"] == first[first.index("--method"):first.index("--method") + 4]
    assert first[first.index("--model") + 1] == "knn"
    assert second[second.index("--method") + 1] == "lasso"
    assert second[second.index("--k") + 1] == "all"
    assert ["--k", "5"] == third[third.index("--k"):third.index("--k") + 2]
    assert third[third.index("--method") + 1] == "mrmr"
    assert third[third.index("--model") + 1] == "xgboost"
    assert ["--fold", "3"] == third[third.index("--fold"):third.index("--fold") + 2]


@pytest.mark.parametrize("output_dir", ["t5_cnn_expert", "t5_cnn_pred"])
def test_run_paths_fit_windows_max_path(output_dir):
    cnn = _yaml("feature_selection_cnn.yaml")
    tables = _yaml("cnn_features_r50.yaml")["tables"]
    cells = matrix_cells(cnn["methods"], cnn["feature_counts"], cnn["models"])
    assert cells
    longest = 0
    for table in tables:
        for method, count, model in cells:
            slug = f"r2_{table['name']}_{method}_k{count}_{model}"
            path = (
                PROJECT_ROOT / "outputs" / output_dir / (".classical-" + "x" * 8)
                / f"{'0' * 22}_{slug}_f5" / "predictions.csv"
            )
            longest = max(longest, len(str(path)))
    assert longest < 260, longest

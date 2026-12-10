import sys
from hashlib import sha256

import numpy as np
import pandas as pd
import pytest
import yaml

from busbra.classical.features import load_classical_features
from busbra.classical.runner import feature_columns, run_classical_fold
from scripts import run_classical, run_selection_matrix


@pytest.mark.parametrize("command", [run_classical, run_selection_matrix])
@pytest.mark.parametrize("is_directory", [False, True])
def test_cli_rejects_invalid_explicit_feature_path(command, is_directory, tmp_path, monkeypatch, capsys):
    feature_path = tmp_path / "handcrafted_expert.parquet"
    if is_directory:
        feature_path.mkdir()
    monkeypatch.setattr(sys, "argv", [command.__name__, "--features", str(feature_path)])

    with pytest.raises(SystemExit) as error:
        command.main()

    assert error.value.code == 2
    assert str(feature_path) in capsys.readouterr().err


def _classification_data(patient_count=100):
    rng = np.random.default_rng(42)
    metadata_rows = []
    feature_rows = []
    for patient_id in range(patient_count):
        label = patient_id % 2
        fold = patient_id % 5 + 1
        for view in ("l", "r"):
            image_id = f"bus_{patient_id:04d}-{view}"
            metadata_rows.append(
                {
                    "ID": image_id,
                    "patient_id": patient_id,
                    "label": label,
                    "fold5": fold,
                }
            )
            feature_rows.append(
                {
                    "ID": image_id,
                    "shape_signal": label + rng.normal(0, 0.4),
                    "BIRADS": label + 2,
                    "label": label,
                    "fold5": fold,
                    "patient_id": patient_id,
                }
            )
    return pd.DataFrame(feature_rows), pd.DataFrame(metadata_rows)


def test_feature_columns_excludes_targets_and_patient_metadata():
    features, _ = _classification_data(patient_count=10)

    assert feature_columns(features) == ["shape_signal"]


def test_feature_columns_excludes_image_level_descriptors():
    columns = ["img_h", "img_w", "img_mean", "centroid_x", "centroid_y", "lesion_area"]
    assert feature_columns(pd.DataFrame([[10] * len(columns)], columns=columns)) == ["lesion_area"]


def test_run_classical_fold_writes_patient_safe_fold_results(tmp_path):
    features, metadata = _classification_data()
    path = tmp_path / "handcrafted_expert.parquet"
    features.to_parquet(path, index=False)
    features, source = load_classical_features("unused.parquet", path, tmp_path, metadata)
    result = run_classical_fold(
        features,
        metadata,
        fold=1,
        model_name="logistic_regression",
        estimator_options={"class_weight": "balanced", "max_iter": 1000, "random_state": 42},
        param_grid={"C": [1.0]},
        val_fraction=0.2,
        inner_splits=2,
        seed=19,
        output_root=tmp_path,
        feature_source=source,
    )

    run_dir = result["run_dir"]
    predictions = pd.read_csv(run_dir / "predictions.csv")
    assert result["metrics"]["auc"] > 0.9
    assert set(predictions["ID"]).isdisjoint(
        metadata.loc[metadata["fold5"] != 1, "ID"]
    )
    assert set(predictions["patient_id"]) == set(
        metadata.loc[metadata["fold5"] == 1, "patient_id"]
    )
    run_config = yaml.safe_load((run_dir / "config.yaml").read_text(encoding="utf-8"))
    assert "BIRADS" not in run_config["feature_columns"]
    assert run_config["validation_auc"] > 0.9
    assert run_config["feature_path"] == path.resolve().as_posix()
    assert run_config["feature_sha256"] == sha256(path.read_bytes()).hexdigest()
    assert run_config["estimator_options"]["random_state"] == 19
    assert "_classical_expert_logistic_regression_f1" in run_dir.name
